gamerule doDaylightCycle false
gamerule doWeatherCycle false
gamerule doMobSpawning false
time set 18000
weather clear
fill 0 99 0 6 103 6 minecraft:gray_concrete hollow
fill 1 99 1 5 99 5 minecraft:spruce_planks
setblock 3 102 3 minecraft:light[level=12]
setblock 3 100 2 kwt:test_prop[facing=north]
setblock 4 100 2 kwt:test_prop[facing=east]
setblock 2 100 2 kwt:test_prop[facing=west]
kill @e[tag=kwt]
summon minecraft:block_display 3.0 101.0 3.0 {Tags:["kwt"],block_state:{Name:"kwt:test_prop",Properties:{facing:"north"}},transformation:{translation:[0f,0.2f,0f],left_rotation:[0f,0.3827f,0f,0.9239f],scale:[0.5f,0.5f,0.5f],right_rotation:[0f,0f,0f,1f]}}
