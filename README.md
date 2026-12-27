# Driftguard

Working title for an original, single-player 2D wave shooter. This repository
contains the project setup only. There is no playable entry point yet.

## Development

Use Python 3.13 and uv. From the repository root, run the following once
with access to PyPI.

~~~powershell
uv sync
git add uv.lock
git commit -m "Lock project dependencies"
~~~

After the first lock, use these checks from the repository root.

~~~powershell
uv sync --locked
uv run --locked ruff check .
uv run --locked ruff format --check .
uv run --locked pyright
uv run --locked pytest
~~~

Select .venv/Scripts/python.exe in VS Code on Windows. The initial smoke
test checks package discovery without opening a window.

## Design proposal

Protect an evacuation convoy through three waves. Enemy ships descend
independently. A raider crossing the bottom costs the convoy one shield
point. A gunner pauses to signal an aimed burst before firing. A player
who chases the raider may have to cross the gunner's line of fire.

1. Introduce raiders alone to teach interception.
2. Introduce gunners alone to teach the warning and dodge timing.
3. Stagger both so the player must choose which threat to tackle first.

Start with three hull points and three convoy shields. Lose if either
reaches zero. Win when the final wave is resolved with both intact.
Try one optional medal for a perfect defence (no breaches). Review
whether players can explain each loss before adding upgrades or bosses.

## First exercise

Build a movement sandbox with placeholder geometry. Decide which state
belongs to the simulation and which belongs to the Arcade window.
Use a fixed simulation step and measure speed in world units per second.

- Hold a direction for one simulated second at 30, 60 and 144 render
  frames per second. Displacement should agree within one simulation step.
- Check that diagonal movement has the same speed as horizontal movement.
- Keep the entire ship visible against every edge.
- Test movement without a display. Verify window close manually.

Keep drawing and keyboard events in Arcade. Pass movement intent to plain
Python logic. Later, record an input sequence and use it to compare
behaviour and timings before and after porting one measured bottleneck.
