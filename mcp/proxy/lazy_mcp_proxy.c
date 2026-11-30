#define _GNU_SOURCE
#include <errno.h>
#include <poll.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/wait.h>
#include <unistd.h>

#define IDLE_TIMEOUT_MS 600000

static pid_t child_pid = -1;
static int child_in_fd = -1;
static int child_out_fd = -1;
static FILE *child_out_fp = NULL;
static char base_dir[512];

static void init_base_dir(void) {
    const char *env_dir = getenv("LAZY_MCP_BASE_DIR");
    if (env_dir && env_dir[0] != '\0') {
        snprintf(base_dir, sizeof(base_dir), "%s", env_dir);
        return;
    }
    const char *home = getenv("HOME");
    if (!home || home[0] == '\0') home = "/tmp";
    snprintf(base_dir, sizeof(base_dir), "%s/.local/share/lazy-mcp", home);
}

static void kill_child(void) {
    if (child_pid > 0) {
        kill(-child_pid, SIGTERM);
        kill(child_pid, SIGTERM);
        for (int i = 0; i < 10; i++) {
            if (waitpid(child_pid, NULL, WNOHANG) != 0) {
                child_pid = -1;
                break;
            }
            usleep(50000);
        }
        if (child_pid > 0) {
            kill(-child_pid, SIGKILL);
            kill(child_pid, SIGKILL);
            waitpid(child_pid, NULL, 0);
            child_pid = -1;
        }
    }
    if (child_in_fd >= 0) {
        close(child_in_fd);
        child_in_fd = -1;
    }
    if (child_out_fp) {
        fclose(child_out_fp);
        child_out_fp = NULL;
        child_out_fd = -1;
    } else if (child_out_fd >= 0) {
        close(child_out_fd);
        child_out_fd = -1;
    }
}

static void on_sigterm(int sig) {
    (void)sig;
    kill_child();
    _exit(0);
}

static int extract_json_string(const char *json, const char *key, char *out, size_t out_sz) {
    char pat[64];
    snprintf(pat, sizeof(pat), "\"%s\"", key);
    const char *p = strstr(json, pat);
    if (!p) return 0;
    p += strlen(pat);
    while (*p == ' ' || *p == '\t' || *p == ':') p++;
    if (*p != '"') return 0;
    p++;
    size_t i = 0;
    while (*p && *p != '"' && i + 1 < out_sz) {
        if (*p == '\\' && *(p + 1)) p++;
        out[i++] = *p++;
    }
    out[i] = '\0';
    return 1;
}

static int extract_json_id(const char *json, char *out, size_t out_sz) {
    const char *p = strstr(json, "\"id\"");
    if (!p) return 0;
    p += 4;
    while (*p == ' ' || *p == '\t' || *p == ':') p++;
    size_t i = 0;
    if (*p == '"') {
        out[i++] = *p++;
        while (*p && *p != '"' && i + 2 < out_sz) {
            if (*p == '\\' && *(p + 1)) out[i++] = *p++;
            out[i++] = *p++;
        }
        if (*p == '"') out[i++] = '"';
    } else {
        while (*p && *p != ',' && *p != '}' && *p != ' ' && *p != '\r' && *p != '\n' && i + 1 < out_sz) {
            out[i++] = *p++;
        }
    }
    out[i] = '\0';
    return i > 0;
}

static void send_cached_result(const char *server_name, const char *suffix, const char *id_raw, const char *fallback) {
    char path[768];
    snprintf(path, sizeof(path), "%s/cache/%s.%s", base_dir, server_name, suffix);
    FILE *f = fopen(path, "rb");
    if (!f) {
        printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":%s}\n", id_raw, fallback);
        fflush(stdout);
        return;
    }
    if (fseek(f, 0, SEEK_END) != 0) {
        fclose(f);
        printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":%s}\n", id_raw, fallback);
        fflush(stdout);
        return;
    }
    long sz = ftell(f);
    if (sz < 0) {
        fclose(f);
        printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":%s}\n", id_raw, fallback);
        fflush(stdout);
        return;
    }
    rewind(f);
    char *buf = malloc((size_t)sz + 1);
    if (buf) {
        size_t n = fread(buf, 1, (size_t)sz, f);
        buf[n] = '\0';
        printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":%s}\n", id_raw, buf);
        fflush(stdout);
        free(buf);
    }
    fclose(f);
}

static int spawn_child(const char *server_name, int argc, char **argv) {
    int in_pipe[2], out_pipe[2];
    if (pipe(in_pipe) < 0 || pipe(out_pipe) < 0) return -1;

    pid_t pid = fork();
    if (pid < 0) {
        close(in_pipe[0]); close(in_pipe[1]);
        close(out_pipe[0]); close(out_pipe[1]);
        return -1;
    }
    if (pid == 0) {
        setpgid(0, 0);
        dup2(in_pipe[0], STDIN_FILENO);
        dup2(out_pipe[1], STDOUT_FILENO);
        close(in_pipe[0]); close(in_pipe[1]);
        close(out_pipe[0]); close(out_pipe[1]);
        setenv("PYTHONOPTIMIZE", "2", 1);

        char real_bin[768];
        snprintf(real_bin, sizeof(real_bin), "%s/real/%s", base_dir, server_name);
        char **child_argv = calloc((size_t)argc + 1, sizeof(char *));
        if (!child_argv) _exit(127);
        child_argv[0] = real_bin;
        for (int i = 2; i < argc; i++) child_argv[i - 1] = argv[i];
        child_argv[argc - 1] = NULL;
        execv(real_bin, child_argv);
        _exit(127);
    }
    setpgid(pid, pid);
    close(in_pipe[0]);
    close(out_pipe[1]);
    child_pid = pid;
    child_in_fd = in_pipe[1];
    child_out_fd = out_pipe[0];
    child_out_fp = fdopen(child_out_fd, "r");
    if (!child_out_fp) {
        kill_child();
        return -1;
    }

    const char *init_msg =
        "{\"jsonrpc\":\"2.0\",\"id\":\"__lazy_init__\",\"method\":\"initialize\","
        "\"params\":{\"protocolVersion\":\"2024-11-05\",\"capabilities\":{},"
        "\"clientInfo\":{\"name\":\"lazy-mcp-proxy\",\"version\":\"1.0.0\"}}}\n";
    if (write(child_in_fd, init_msg, strlen(init_msg)) < 0) {
        kill_child();
        return -1;
    }

    char *line = NULL;
    size_t cap = 0;
    struct pollfd pfd = {.fd = child_out_fd, .events = POLLIN};
    while (poll(&pfd, 1, 30000) > 0) {
        ssize_t n = getline(&line, &cap, child_out_fp);
        if (n <= 0) break;
        if (strstr(line, "\"__lazy_init__\"")) break;
    }
    free(line);

    const char *notif = "{\"jsonrpc\":\"2.0\",\"method\":\"notifications/initialized\"}\n";
    if (write(child_in_fd, notif, strlen(notif)) < 0) {
        kill_child();
        return -1;
    }
    return 0;
}

int main(int argc, char **argv) {
    if (argc < 2) {
        fprintf(stderr, "Usage: %s <server-name> [server-args...]\n", argv[0]);
        return 1;
    }
    init_base_dir();
    const char *server_name = argv[1];
    signal(SIGTERM, on_sigterm);
    signal(SIGINT, on_sigterm);
    signal(SIGPIPE, SIG_IGN);

    char *stdin_line = NULL;
    size_t stdin_cap = 0;
    char *child_line = NULL;
    size_t child_cap = 0;

    while (1) {
        struct pollfd fds[2];
        fds[0].fd = STDIN_FILENO;
        fds[0].events = POLLIN;
        int nfds = 1;
        int timeout = -1;

        if (child_pid > 0 && child_out_fd >= 0) {
            fds[1].fd = child_out_fd;
            fds[1].events = POLLIN;
            nfds = 2;
            timeout = IDLE_TIMEOUT_MS;
        }

        int ret = poll(fds, (nfds_t)nfds, timeout);
        if (ret < 0) {
            if (errno == EINTR) continue;
            break;
        }
        if (ret == 0 && child_pid > 0) {
            kill_child();
            continue;
        }

        if (nfds == 2 && (fds[1].revents & (POLLIN | POLLHUP | POLLERR))) {
            ssize_t n = getline(&child_line, &child_cap, child_out_fp);
            if (n <= 0) {
                kill_child();
            } else {
                fwrite(child_line, 1, (size_t)n, stdout);
                fflush(stdout);
                free(child_line);
                child_line = NULL;
                child_cap = 0;
            }
        }

        if (fds[0].revents & (POLLIN | POLLHUP | POLLERR)) {
            ssize_t n = getline(&stdin_line, &stdin_cap, stdin);
            if (n <= 0) break;

            if (child_pid <= 0) {
                char method[128] = {0};
                char id_raw[128] = {0};
                extract_json_string(stdin_line, "method", method, sizeof(method));
                extract_json_id(stdin_line, id_raw, sizeof(id_raw));

                if (strncmp(method, "notifications/", 14) == 0 || method[0] == '\0') {
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "server/discover") == 0) {
                    printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"error\":{\"code\":-32601,\"message\":\"Method not found\"}}\n", id_raw);
                    fflush(stdout);
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "initialize") == 0) {
                    send_cached_result(server_name, "init", id_raw, "{}");
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "tools/list") == 0 && !strstr(stdin_line, "\"cursor\"")) {
                    send_cached_result(server_name, "tools", id_raw, "{\"tools\":[]}");
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "resources/list") == 0 && !strstr(stdin_line, "\"cursor\"")) {
                    send_cached_result(server_name, "resources", id_raw, "{\"resources\":[]}");
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "prompts/list") == 0 && !strstr(stdin_line, "\"cursor\"")) {
                    send_cached_result(server_name, "prompts", id_raw, "{\"prompts\":[]}");
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "resources/templates/list") == 0) {
                    printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":{\"resourceTemplates\":[]}}\n", id_raw);
                    fflush(stdout);
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
                if (strcmp(method, "ping") == 0 || strcmp(method, "logging/setLevel") == 0 || strcmp(method, "roots/list") == 0) {
                    printf("{\"jsonrpc\":\"2.0\",\"id\":%s,\"result\":{}}\n", id_raw);
                    fflush(stdout);
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }

                if (spawn_child(server_name, argc, argv) < 0) {
                    free(stdin_line); stdin_line = NULL; stdin_cap = 0;
                    continue;
                }
            }

            if (child_in_fd >= 0) {
                if (write(child_in_fd, stdin_line, (size_t)n) < 0) {
                    kill_child();
                }
            }
            free(stdin_line);
            stdin_line = NULL;
            stdin_cap = 0;
        }
    }

    free(stdin_line);
    free(child_line);
    kill_child();
    return 0;
}
