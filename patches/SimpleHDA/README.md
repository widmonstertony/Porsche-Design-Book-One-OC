# Display audio guard for SimpleHDA 1.0.3

The patch changes only the generated VoodooHDA backend. It requires the 9d71
controller, 152d:1147 subsystem, layout 71 and Intel 8086:280b at CAD 2.
Polling backs off when both external framebuffers are idle. Display power
commands are skipped only if all three HDMI engines have never been activated.
Missing or ambiguous topology keeps the upstream path. Test dock audio after
wake before relying on it. The internal Realtek codec retains the upstream path.

## Source and verification

Start from [SimpleHDA v1.0.3](https://github.com/laobamac/SimpleHDA/tree/v1.0.3)
and its pinned dependencies. Keep the upstream [notices](https://github.com/laobamac/SimpleHDA/blob/v1.0.3/NOTICE.md)
and [licenses](../../Licenses/SimpleHDA/). See [Verification.json](Verification.json)
for revisions and the public binary hash. The machine ran a build from the
same patched source. A separate clean build removes personal build paths.
It has passed the project verifier and still needs a hardware boot test.

Apply [audio.patch](audio.patch) from the upstream root after generating
`Generated/Voodoo/VoodooHDADevice.cpp` and before compiling the backend.
The unmodified generated file has SHA-256
`b305d2330b5bfb53e9ba56cbef5f5a2a0891236176b00f716b9788ffde0c4ef6`.
The upstream prepare phase regenerates the file. To keep the change on clean
builds, insert the following after the loop that writes the Voodoo source
files in `Tools/prepare_voodoo.py`, immediately before `pin_source = ...`.
Put a copy of audio.patch at the upstream root.

```python
subprocess.run(["/usr/bin/patch", "-F", "0", "-p1", "-i", str(root / "audio.patch")],
               cwd=root, check=True)
```

Then run the upstream Release build and verification. Check that the output
contains the marker `BookOneDisplayAudioGuard`. The included guard.cpp is
the same helper code isolated for the local topology test.

```sh
clang++ -std=c++14 test.cpp -o /tmp/bookone-audio-test
/tmp/bookone-audio-test
```

To undo just the audio change, recover the complete SimpleHDA bundle from
the [previous snapshot](https://github.com/widmonstertony/Porsche-Design-Book-One-OC/tree/fc0469e/EFI/OC/Kexts/SimpleHDA.kext).
Keep layout 71 and `-shdavd`. Display audio command timeouts can return.
