# Style guide: how these videos are written and cut
Measured on the 20-minute reference: 618 cuts in 1,198 seconds, so **one cut every 1.9 seconds on average**; most shots last 1 to 3 seconds, a few hold 5 to 8 while something keeps moving.

## Script
- Second person, present tense: "You wake up. The house is empty." Short spoken sentences, 4 to 14 words, one image per sentence. If you cannot picture a sentence, rewrite it.
- **0-10 s, hook**: the impossible question, then at once the first concrete, odd image. No greeting, no "in this video".
- **To 15%**: normal life with one strange rule nobody explains.
- **15-75%, escalation**: three to six chapters. Each raises the size of the problem (home -> village -> everyone) and plants one clue. End every chapter on a small question.
- **75-90%, turn**: the clue pays off; the thing we believed was wrong.
- **Last 10%**: a quiet emotional beat, then one last line that reopens the question.
- Running gags work: a repeated chore, a face the same person always makes. Bring one back changed at the end.
- Give numbers a picture ("three kilometres" -> the road, a map, tired legs).
- A laugh or a surprise every 20 to 30 seconds. Danger is comic, never bloody.
- Write for the ear: contractions, no brackets, no abbreviations, numbers as they are said.

## Turning a sentence into shots
One sentence is usually 1 to 3 shots. Cut on the word that changes the picture, a hair (0.05-0.1 s) before it is spoken.
Patterns that keep working:
- **Say -> show -> react**: wide action, insert of the object, close face.
- **Overtake gag**: long tracking side shot, then front two-shot, then close reaction, then an insert of the proof (dial, clock, note), then over-the-shoulder.
- **Escalation triple**: same framing three times, bigger each time (the only allowed repeat).
- **Reveal**: back view of the hero, camera pushes past to what they see.
- **Time passing**: same set, season or time changed (`summer -> autumn -> winter`, `day -> sunset -> night`).

## Camera
- About 25% wide, 35% full or medium, 25% close, 15% inserts. Never two shots in a row with the same person, size and angle: change size by two steps or the yaw by 25 degrees or more.
- Mostly still or a slow push. Fast moves only on a joke or a shock. Shake for impacts, at most half a second.
- Keep screen direction: someone walking right keeps walking right until we see them turn.
- 16:9: put the face on a third, leave space where they look. 9:16: one or two people per shot, faces in the upper half, stack things in depth instead of side by side.
- The hero is a visitor, not the wallpaper: on screen in under half the shots. Between their appearances, show the world the words describe: a place (wide), a thing (insert), a screen (drawn phone, laptop or game UI), or a metaphor a child can read at a glance (factory = system, slot machine = luck, doorway of light = choice). If a shot works under any narration, it works under none: cut it.
- Screens and games are played over-the-shoulder (`size:'ots'`), never as a floating phone beside a talking head.
- Endings land on one strong held image (the hero stepping into the light, the door, the revealed thing): slow push, then fade. No hard cut to black mid-gesture.

## Acting
- The resting face is half-lidded and unimpressed (`flat`, `smirk`). That is the joke of the series: calm face, absurd event. Save the big round eyes (`shock`, `puppy`, `scared`) for real peaks.
- Change the pose or the face within a shot whenever the thought changes; put the change 0.1 s before the word.
- Walks: relaxed, small bounce, arms swing. Listeners react too, never freeze.

## The cast
`hero` red hoodie, bald round head, "you" - `boy` younger you, blond, striped T-shirt - `grandma` grey bun, glasses, wine cardigan, knows more than she says - `postman` red cap and jacket, moustache, yellow scooter - `man` neighbour or dad, plaid shirt - `woman` mum or teacher, bob hair, coral cardigan. New people are variations of these (see engine.md).

## Sound
The voice leads. Effects are dry, short and a little late-comic: the joke lands on the picture, the sound confirms it. Silence before a reveal is stronger than any noise.

## Captions
Burned in, always (style keys in `references/engine.md`). Bold modern type, white on a dark rounded pill, thin dark outline, soft shadow; spoken keywords in yellow; the word being spoken underlined and lifted a touch. Two lines at most, centred low in the safe area (above the film bar in 9:16), never covering a face or the prop the shot is about. Captions transcribe the narration **in its own language**: Hinglish stays Hinglish, spelled as it sounds; do not translate or tidy it into English. Preview them on real frames (`captions.py --preview`) before rendering, and let the user veto the style. Sync is audio-first: a cue starts at its first spoken word, ends with its last word, and never sits stale across a long pause (`sync_report.json` proves it per project).
