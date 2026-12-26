# TODO: Complete the fricking Game

Prompts for Antigravity AI

## Notes: 
    Some of these are best completed by human me. But most are tasks suitable for AI.
    The Question section has all the questions I have for the AI that I would like answered
   
    When you, antigravity, have completed any of the following items, please `git add` and `git commit` the feature. And also cross the item off this list with ~~
    
    If the items are in the backlog, move them to the correct category when they are finished

### Questions for you:
   
### Backlog:
   * *(Idea for later)* Item that helps you find the Seal Key (compass / dowsing charm)
### Game Balance:
   * ~~The player's speed scales way too quickly. The items need to make the speed scale less.~~
   * ~~Player should have a little less stamina to start out with~~
   * ~~The first couple depths cannot have BoomBugs or Demon Bats they are too powerful~~
   * ~~Make glow mushrooms less frequent in deeper depths~~
   * ~~Make hearth/player light nonlinear (sharp dimming below 25% Hearth; linear bar)~~

### Game Content:
   * ~~Rotate shop items each time you delve (4 items incl. repeatable Healing Potion usable from inventory)~~
   * ~~From the Game spec document, there are a couple bugs outlined. If you could copy hte names of the bugs below this line in the TODO document then that would be handy because I think they should be done one ata time with fine tuning before progressing on.~~
       * **Variants / Species:**
           * Standard Bug (HP 30, DMG 5, Atk 1.0s, Spd 20, Def 0)
           * Fast Bug (HP 20, DMG 3, Atk 0.6s, Spd 25, Def 0 — skinnier, faster)
           * Tanky Bug (HP 40, DMG 10, Atk 1.6s, Spd 15, Def 2 — larger, heavier)
           * Toxic Bug (HP 30, DMG 5, Atk 1.3s, Spd 20/15, Def 0 — debuff, ranged or hit-and-run)
           * Support Bug *(concept)* — fast red bug buffing other bugs
           * Camouflage Bug *(concept)* — blends in like rock, ambushes player
           * Horned Bug *(concept)* — charge-up triceratops dash attack with knockback
       * **Cave Creatures:**
           * Boom Bug (one-hit kill, dashes and explodes on contact)
           * Tentakill (wall ambusher using FABRIK; grabs/damages, vanishes when hit)
       * **Bosses:**
           * Big Boi
           * Tail
           * Holes
           * Segmented
           * Queen (final bug boss, stationary spawner with phase 2)

### Dev:

### Bugs:
   * ~~Sometimes inventory does not toggle during game~~ (fixed stale `exit_btn.clicked` locking close on reopen)
   * ~~Entrance portal and exit portal should have much smaller colliders~~
   * ~~Weapon animations only appearing in top-left corner of the map~~ (fixed FX world-space `rect` culling)

### Menu:
   * Organize fonts. Sort by readability  - human assistance needed
   * Improve Title screen

### Graphics:
   * ~~Use premade images for all gloves, boots (`boots.png`), and necklaces~~
   * Effect
       * ~~Weapon slice~~ (fixed world-space `rect` culling)
   * ~~Menu transitions~~
   * ~~Improve splats (weird resolution)~~
   * Coin
       * Needs new image
   * ~~Add animation~~
       * ~~Sword~~
       * ~~Throwing Knives~~
       * ~~Axe~~
       * ~~Mace~~

### Build:

### Optimization:
   * Do you see any options for making things more modular?


