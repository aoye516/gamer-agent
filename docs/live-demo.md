# From one plan to twenty receipts

[Back to the README](../README.md) · [简体中文](live-demo.zh-CN.md) · [Timing data](assets/live/timeline.json)

The films use recorded play from *Romance of the Three Kingdoms IX* at the original 60 frames per second, without sound. The only addition is one line under the picture that says who is acting, which order it is and how fast the film runs. System 2’s words come from the decision window in the same recording.

## Liu Bei, turn 242

[Short film, 49 s](assets/live/turn-242.en.mp4) · [Full version, 2 min 16 s](assets/live/turn-242-full.en.mp4) · The turn takes place in early October 226.

Both versions speed up only System 2’s thinking, from 10.4 seconds to 2.6. System 1 always plays at 1×. The short film leaves out 31 seconds. The full version has no cuts.

| Short | Full | What to watch |
|---:|---:|---|
| 00:00.0 | 00:00.0 | System 2 plans the turn, at 4×. |
| 00:02.6 | 00:02.6 | System 2 decides. The line below the picture shortens and translates its words. |
| cut | 00:07.5 | System 1 checks garrisons once and transport options twice, then lines up its orders. The screen barely moves. |
| 00:08.1 | 00:39.1 | The pointer moves. The first order rewards two officers. |
| 00:14.7 | 00:45.7 | Order 1 is accepted. |
| 00:36.7 | 01:07.7 | Order 4 is accepted. Three convoys with 50,000 troops are on the road. |
| 00:45.4 | 01:16.4 | Order 6 is accepted. The short film holds here. |
| | 02:13.6 | Order 20 is accepted, and the turn is about to end. |

The game accepted 17 orders on turn 241, including four training orders and no convoys. This excerpt translates the decision System 2 displayed at the start of turn 242.

> Our reserves are piling up in the rear. We sent no new convoys last turn. We’ll lose time if we just keep training. Move troops first, then handle city work.

System 2 made **one model call in 10.948 seconds**. System 1 made **four calls totaling 34.521 seconds**. Three further calls for turn events took 12.935 seconds. A call can produce multiple orders. The game processes them in sequence. The first and last accepted orders were **87.970 seconds** apart. The entire turn took **241.847 seconds**. The intervals overlap. The table uses the first order as time zero.

After each departure, the game recorded how many officers remained. Ye went from three to two to one. Jinyang went from two to one. Orders 12 and 13 put the remaining officers to work farming in Jinyang and recruiting in Ye.

## Order by order

| No. | Elapsed seconds | City | Order | Recorded effect |
|---:|---:|---|---|---|
| 1 | 0.000 | Ye | Rewards | 2 officers |
| 2 | 7.326 | Ye | Transport | Guan Jie · 10,000 to Ji |
| 3 | 14.436 | Ye | Transport | Yu Hui · 10,000 to Pingyuan |
| 4 | 22.013 | Jinyang | Transport | Pei Zhi · 30,000 to Ji |
| 5 | 26.357 | Ji | Training | Morale +3 |
| 6 | 30.700 | Ji | Patrol | Support +8 |
| 7 | 35.291 | Ji | Farming | Farms +7 |
| 8 | 39.476 | Ji | Fortify | Walls +10 |
| 9 | 44.130 | Pingyuan | Training | Morale +5 |
| 10 | 48.295 | Nanpi | Training | Morale +3 |
| 11 | 52.016 | Nanpi | Farming | Farms +4 |
| 12 | 55.362 | Jinyang | Farming | Farms +4 |
| 13 | 58.888 | Ye | Recruit | +2,820 troops |
| 14 | 62.322 | Chang’an | Training | Morale +1 |
| 15 | 65.924 | Chenliu | Trade | Trade +4 |
| 16 | 70.254 | Xuchang | Trade | Trade +1 |
| 17 | 74.405 | Anding | Recruit | +1,290 troops |
| 18 | 78.984 | Anding | Training | Morale +1 |
| 19 | 83.689 | Wan | Trade | Trade +1 |
| 20 | 87.970 | Xicheng | Recruit | +2,220 troops |

The three convoys were still on the road at the start of turn 243. The arrival notices named Guan Jie and Pei Zhi at Ji and Yu Hui at Pingyuan. Of **50,000 dispatched**, **40,000** went to Ji. On turn 244 Zhang Fei and Zhang Ren led another **50,000** from Ji to Beiping. That was a separate deployment and should not be read as the same troops.

## How we timed it

[Play the 28-second comparison](assets/live/twenty-four-seconds.en.mp4). The first two seconds show the training notices. Both sides then play continuously at 1× for 24 seconds, including menus, dialogs and waits. The last two seconds hold the result. The preview on the front page runs for the same time. Counters follow logged commands. A game dialog can appear before the corresponding record.

| Time from training | He Jin · Nov 1 recording | Liu Bei · Dec 29 recording |
|---:|---|---|
| 0.000 s | Train in Jinyang, morale reaches 96 | #10 · Train in Nanpi, morale reaches 96 |
| 3.721 s | | #11 · Farm in Nanpi |
| 7.067 s | | #12 · Farm in Jinyang |
| 10.593 s | | #13 · Recruit in Ye |
| 14.027 s | | #14 · Train in Chang’an |
| 17.629 s | | #15 · Trade in Chenliu |
| 21.959 s | | #16 · Trade in Xuchang |
| 23.505 s | Farm in Chang’an | |

We selected clips with matching order types and the same final morale to make the wait visible. The game dates, rulers, objectives, models and tools differ. Counts include new accepted game orders inside the window. They exclude lookups, clicks, the reference training and orders still pending.

To check how typical these clips were, we extracted **every within-turn training order immediately followed by farming** in each sample. The earlier recording covers 11 turns bounded by 12 successive turn advances. The later sample covers 352 complete turns. Both commands must succeed. Any intervening order or failure breaks the pair. The earlier clock uses tool results and the later clock uses logged orders. Weighting each pair equally gives median gaps of **22.830 s** (13 pairs) and **4.181 s** (139 pairs). These intervals include more than model inference.

[Figure 4 of the timing report](../paper/Timing-Report.pdf) uses a different early session with 91 routine pairs for **18.22 s**. The later **4.17 s** uses 2,994 routine pairs in the Liu Bei campaign. That analysis covers six order types in any adjacent combination.

### Check the numbers

Run this at the repository root. The public data file contains selected relative times, abbreviated orders and sorted intervals for the two samples. It supports checks of the published arithmetic. The original recordings and operational logs remain private.

```sh
node --input-type=module <<'JS'
import { readFileSync } from 'node:fs'
const { turn, comparison, trainingThenFarming } =
  JSON.parse(readFileSync('docs/assets/live/timeline.json', 'utf8'))
const orders = turn.accepted
console.log(orders.length, orders.at(-1).msSinceFirst)  // 20 87970
console.log(orders.reduce((sum, row) => sum + (row.troops ?? 0), 0))  // 50000
for (const side of ['early', 'later']) {
  const gaps = trainingThenFarming[side].sortedMs
  const i = Math.floor(gaps.length / 2)
  const median = (gaps[i] + gaps[gaps.length - 1 - i]) / 2
  const count = comparison[side].additional
    .filter(o => o.ms > 0 && o.ms <= comparison.duration).length
  console.log(side, count, gaps.length, median)  // early 1 13 22830 | later 6 139 4181
}
JS
```
