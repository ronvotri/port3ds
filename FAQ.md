# PuebloCTR: frequently asked questions

### Will there be a version for the original (Old) 3DS?

Not as it is now, and a "potato mode" wouldn't save it either. The game is held back by the processor: there are
many enemies and other objects on screen, in fairly large areas. On the New 3DS the game already keeps three of its
four processor cores busy at 804 MHz. The Old 3DS has two cores at 268 MHz and half the memory, so by my estimate a
fight would run at about 5-8 frames per second.

My focus now is making the game run well on the New 3DS. An Old 3DS version would be a separate big project. I may
take it on once the New 3DS work is done, or someone else may make one in the meantime.

### Will there be stereoscopic 3D?

Of course, 3D is the first thing that comes to mind on a console called the 3DS. The problem is that 3D means drawing
every scene twice. I have tried it: it looks great, but in the first village the frame rate drops from about 30 to
under 20. I'd really like to add it, but first the game needs more optimization. I'll try to bring 3D in the future.

### Will there be extra content, like Separate Ways?

This is a port of the GameCube version, and Separate Ways is not part of it (it came later, with the PS2 release), so
it isn't possible for now. The extras that are on the GameCube discs, Assignment Ada and The Mercenaries, are part of
the game and unlock the same way as on the GameCube.

### Why aren't the game's name and logo on the HOME Menu icon?

The game's name and logo belong to Capcom, and I don't want to use someone else's property. In the future you'll be
able to put your own picture, title and sound on the CIA, so you can choose the look yourself.

### Why the GameCube version and not the PS2 or Wii one?

Because only the GameCube version has been decompiled: fans have rebuilt its code, function by function, into source
code that can be compiled again. This port (and CubeEvil4, which it is built on) starts from that. There is nothing
like it for the PS2 or Wii versions.

### When will the game run at a steady frame rate everywhere?

The easy optimizations ran out long ago. Each recent improvement has taken long hours and days of benchmark runs,
dozens of times over, with profiling and changes, to gain 1-2 frames per second. So that I don't disappear for weeks
and can release more often, I add new features and fixes alongside the optimization work.

I also don't want to turn the game into a potato version with everything cut to the bone. There are hidden graphics
options I use for testing: no fog at all, a shorter draw distance, simpler exploding heads on enemies. Simpler head
explosions do help the speed, but the game loses its charm at once: firing a shotgun into a crowd and watching heads
burst is what makes this game what it is. So I make such cuts very carefully, to keep the atmosphere and the fun of
the original.

### Please port this other game too!

This game is my first porting project. Three things came together: it is one of my favourite games, it has been
decompiled, and a port looked possible on the 3DS hardware. Not many projects tick all three boxes.

It matters a lot to me that it's a game I care about: that's the only way I stay motivated. And because I know and
love the game I'm porting, I know what the port needs and how to use what the 3DS can do to make the game better, so
that I enjoy it even more myself. If I ported a game I'm not into, I wouldn't know, for example, what to put on the
bottom screen.

### Please add this, and this, and that!

I read every comment I can reach, put the ideas on my to-do list and try them out. For example, someone suggested
aiming with the bottom screen. I built it, like the Wii's pointer, and it turned out to be very awkward: holding a
heavy 3DS in one hand and aiming with the stylus in a game this fast is madness. Every idea gets tried, and the good
ones make it into a release: the weapons on the D-pad, for example, came from a comment under my YouTube video.

### I have a problem. How do I tell you?

Open an [issue on GitHub](../../issues). Please include the version (top
right corner of the settings screen), what happened and where in the game, your discs' edition (European, US or
Japanese), and the file `/3ds/pueblo/crash.txt` if there is one. More in the README:
[Troubleshooting](README.md#troubleshooting) and [Bugs](README.md#bugs).
