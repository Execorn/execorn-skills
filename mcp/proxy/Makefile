CC ?= gcc
CFLAGS ?= -O2 -Wall -Wextra -Werror
PREFIX ?= $(HOME)/.local

all: lazy_mcp_proxy

lazy_mcp_proxy: lazy_mcp_proxy.c
	$(CC) $(CFLAGS) $< -o $@

install: lazy_mcp_proxy
	install -d $(PREFIX)/bin $(HOME)/.local/share/lazy-mcp/real $(HOME)/.local/share/lazy-mcp/cache
	install -m 755 lazy_mcp_proxy $(PREFIX)/bin/lazy_mcp_proxy

clean:
	rm -f lazy_mcp_proxy

.PHONY: all install clean
