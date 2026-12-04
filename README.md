<div>
    <h1>bytebeats</h1>
    <h2>tunes from one line of C code</h2>
</div>

Originally inspired by [viznut](https://www.youtube.com/watch?v=tCRPUv8V22o) and [Bisqwit](https://www.youtube.com/watch?v=L9KLnN0GczI)

### How to listen

**Linux** (requires `alsa-utils`)

```sh
cc <SONG>.c -o <SONG> && ./<SONG> | aplay -f U8 -r 8000
```

Alternatively, skip compilation to disk and output to RAM

```sh
cc ./src/<SONG>.c -o /dev/shm/bb && /dev/shm/bb | aplay; rm -f /dev/shm/bb
```

(replace `<SONG>` with the actual filename prefix)
