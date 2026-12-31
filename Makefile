CFLAGS = -O3 -march=native -Wall -Wextra

all: ant visits reach resample reads mirror turning closed count_exact

ant: ant.c
	$(CC) $(CFLAGS) -o $@ $< -lm

visits: visits.c
	$(CC) $(CFLAGS) -o $@ $<

reach: reach.c
	$(CC) $(CFLAGS) -o $@ $<

resample: resample.c
	$(CC) $(CFLAGS) -o $@ $<

reads: reads.c
	$(CC) $(CFLAGS) -o $@ $<

mirror: mirror.c
	$(CC) $(CFLAGS) -o $@ $<

turning: turning.c
	$(CC) $(CFLAGS) -o $@ $<

closed: closed.c
	$(CC) $(CFLAGS) -o $@ $<

count_exact: count_exact.c
	$(CC) $(CFLAGS) -o $@ $< -lm

test: all
	python3 -m pytest -q

# the third instance's gate walk on arbitrary graphs, needed only by independent/derivation/lattices_check.py
lattices:
	$(CC) -O3 -o independent/derivation/gw independent/derivation/gw.c
	$(CC) -O3 -DINSTR -o independent/derivation/gwx independent/derivation/gw.c

clean:
	rm -f ant visits reach resample reads mirror turning closed count_exact

.PHONY: all test lattices clean
