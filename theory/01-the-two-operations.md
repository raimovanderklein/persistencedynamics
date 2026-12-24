# The two operations

A persistor does two things. It **holds**: it keeps what it has gathered present, configured and ready to use. A membrane holds the inside of a cell; an immune system holds the memory of past infections. It **crosses**: it reaches across its own boundary to engage something beyond it. A cell signals to its neighbours; a T-cell engages its target. Holding keeps the system continuous with its own past. Crossing makes it continuous with what comes next. Both cost work, and a system that stops doing either stops persisting.

At any moment each operation is **active**, doing work now, or **latent**, set up but not doing work now. Latent is not absent: a latent hold can be switched back on. Two operations with two states each give four combinations, and each combination is a regime.

## Cross follows hold

Hold and cross are not two independent switches. Each acts on the other, two relations for each:

1. **While hold is active, it raises cross.**
2. **While cross is active, it empties hold.**
3. **While hold is latent, cross fades.**
4. **While cross is latent, hold refills.**

The first and third say that cross follows hold. The second and fourth say that cross spends what hold keeps. Active and latent say which side of its midpoint an operation is on; raising and fading say which way it is moving. Cross can be rising while it is still latent, and falling while it is still active.

<!-- fig:relations -->

The two act on each other with opposite signs: hold feeds cross, cross consumes hold. Two operations that fed each other would lock with both active, and two that consumed each other would settle. One feeding and one consuming turn around the point between them. In each regime two of the four relations are at work:

| Regime | Hold | Cross | Relations at work | What happens |
| --- | --- | --- | --- | --- |
| Potentiality | active | active | 1 and 2 | Cross climbs toward its peak while it begins to empty hold |
| Construction | latent | active | 2 and 3 | Hold empties toward its trough while cross begins to fade |
| Encounter | latent | latent | 3 and 4 | Cross fades toward its trough while hold begins to refill |
| Conservation | active | latent | 4 and 1 | Hold refills toward its peak while cross begins to rise |

In every regime one operation is being driven across its midpoint and the other away from it, so no regime is a resting state. The point between the four is one: hold and cross both exactly on their midpoint, loss and refill in balance. All four relations point to it, and when cross follows hold by a simple lag, every swing dies and the system settles there. A persistor goes round itself only when that point is out of reach. In and out can take turns and never cancel, as in a tipper that is either filling or tipping. Cross can answer late and strongly enough to overshoot the middle each time. Or the pieces below keep knocking a dying swing back into motion. Otherwise its rounds run one level down, out of step.

One quantity feeding another that consumes it, with a delay, is a familiar loop: charge and current in a circuit, a predator and its prey. What the theory adds is that every system that outlasts its own passing runs this loop between keeping and reaching, at some level.

## Why lasting needs it

Everything passes. Most things run out, and what we still see is what returned in time. Cross follows hold is not a rule laid on top of that: it follows from it. Four plain facts are enough. What is held is lost over time. What is held changes only by what comes in and what goes out. Things come and go in pieces, and there is only so much room. And the world knocks things about, from either side, without warning. Here cross is the net flow out, so refilling faster when hold is low counts as cross too.

If cross does not answer how full hold is, the knocks add up. Take one run of knocks that always pushes up and one that always pushes down: without an answer, the two drift apart by twice the knock at every step, and one of them leaves any finite room. So a thing that stays within its room under every run of knocks has a cross that answers hold. This step is proven and checked by computer. It says that cross must answer, not how strongly, how late or in how many places. With random knocks nothing is certain, but the gap is large: in a simulation with room for 40, the median life is about 300 steps without an answer, and beyond 60,000 with a weak one.

<!-- fig:knocks -->

The pieces then force a round. A thing made of pieces, in finite room, has only so many states that can be told apart, and a thing that keeps changing without ending must come back to a state it was in before. So whatever lasts goes round at some level. Once the thing itself goes round, with hold and cross each passing its midpoint and each passage taking time, the four regimes follow in the order of [step 4](04-why-this-order.md).

The argument has limits, and each one is part of the theory:

- **A round need not show at the level you look at.** A steady flame is a crowd of small places, each filling and emptying, out of step. Together they average out, and the swing of the whole shrinks as one over the square root of their number. A swing much larger than that means the places act together, or follow an outside clock.
- **A thing goes round itself only if it cannot rest halfway.** The ways it can be kept from resting are described above.
- **Without pieces there need be no round.** A smooth bathtub with a running tap lasts and never goes round. In a world of atoms this assumption is mild, but it is an assumption.
- **Things that hardly pass fall outside it.** A proton has not renewed itself once in the age of the universe, and the argument says nothing about it. Passing also belongs to the situation: a free neutron decays in about a quarter of an hour, and in most nuclei it does not.
- **A round does not make a persistor.** A planet's orbit goes round without refilling anything, and a tide pool goes round because the Moon does.

Each step is known on its own. That lasting populations need losses that answer their numbers goes back to Alexander Nicholson in 1933, and that any steady flow through finitely many states splits into closed rounds to Terrell Hill and Jürgen Schnakenberg. Persistence Dynamics reads the chain in terms of hold and cross. The chain does not prove the rest of the theory, and it does not give the ratio between levels.

## Two waves

When each operation answers the other in proportion and nothing is lost, the relations give two waves of the same period, one quarter of a period apart. When one is at its peak, the other is passing its midpoint. Each operation is active while its wave is above the midpoint and latent while it is below. With θ the position on the cycle, starting at Potentiality:

<!-- eq: hold = (1 + cos <i>θ</i>) / 2, &nbsp;&nbsp;&nbsp; cross = (1 + sin <i>θ</i>) / 2 -->

<!-- fig:waves -->
