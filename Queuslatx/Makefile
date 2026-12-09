CC = gcc
CFLAGS = -Wall -Wextra -g

SRCDIR = src
SRCS = $(addprefix $(SRCDIR)/,main.c seat.c queue.c file_io.c)
OBJS = $(SRCS:.c=.o)
EXEC = waiting_list

all: $(EXEC)

$(EXEC): $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

$(SRCDIR)/%.o: $(SRCDIR)/%.c
	$(CC) $(CFLAGS) -c $< -o $@

clean:
	rm -f $(OBJS) $(EXEC)
