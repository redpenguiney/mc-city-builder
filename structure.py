import math
import random
from command import *
from enum import Enum

class TEMPLATEBLOCK(Enum):
    WALL1 = "WALL1",
    WALL2 = "WALL2",
    ROOF1 = "ROOF1"
    GLASS = "GLASS"
    FLOOR1 = "FLOOR1"
    STAIRS = "STAIRS"
    DOOR1 = "DOOR1"
    BED1 = "BED1"
    LOGY = "LOGY"
    WOOL1 = "WOOL1"

class Placeable:
    def __init__(self, blocks):
        # print("Loading ", data)

        self.width = len(blocks)
        self.height = len(blocks[0])
        self.depth = len(blocks[0][0])

        assert(self.width > 0)
        assert(self.height > 0)
        assert(self.depth > 0)

        class region:
            def __init__(self, x1, y1, z1, x2, y2, z2, id):
                self.x1 = x1
                self.x2 = x2
                self.y1 = y1
                self.y2 = y2
                self.z1 = z1
                self.z2 = z2
                self.id = str(id)     
                assert(type(id) == str or type(id) == TEMPLATEBLOCK)               

        regions = [[[None for k in range(self.depth)] for j in range(self.height)] for ii in range(self.width)]
        for x in range(0, self.width):
            for y in range(0, self.height):
                for z in range(0, self.depth):
                    regions[x][y][z] = region(x, y, z, x, y, z, blocks[x][y][z])


        # if (reverseZ):
        #     for x in range(0, self.width):
        #         for y in range(0, self.height):
        #             regions[x][y].reverse()
        # if (reverseY):
        #     for x in range(0, self.width):
        #         regions[x].reverse()
        # if (reverseX):
        #     regions.reverse()

        # z sweep
        for x in range(0, self.width):
            for y in range(0, self.height):
                currentRun: None|region = None
                for z in range(0, self.depth):

                    if currentRun == regions[x][y][z]:
                        continue

                    if not currentRun: 
                        currentRun = regions[x][y][z]
                    elif currentRun.id == regions[x][y][z].id:
                        regions[x][y][z] = currentRun
                        currentRun.z2 += 1
                    else:
                        currentRun = regions[x][y][z]

        # y sweep
        for x in range(0, self.width):
            for z in range(0, self.depth):
                currentRun: None|region = None
                for y in range(0, self.height):
                    if currentRun == regions[x][y][z]:
                        continue
                    if not currentRun: 
                        currentRun = regions[x][y][z]
                    elif currentRun.id == regions[x][y][z].id and currentRun.x2 == regions[x][y][z].x2 and currentRun.z2 == regions[x][y][z].z2:
                        regions[x][y][z] = currentRun
                        currentRun.y2 = max(currentRun.y2, y)
                        currentRun.y1 = min(currentRun.y1, y)
                        # assert(currentRun.y2 >= currentRun.y1)
                    else:
                        currentRun = regions[x][y][z]

        # x sweep
        for z in range(0, self.depth):
            for y in range(0, self.height):
                currentRun: None|region = None
                for x in range(0, self.width):
                    if currentRun == regions[x][y][z]:
                        continue
                    if not currentRun: 
                        currentRun = regions[x][y][z]
                    elif currentRun.id == regions[x][y][z].id and currentRun.y1 == regions[x][y][z].y1 and currentRun.y2 == regions[x][y][z].y2 and currentRun.z1 == regions[x][y][z].z1 and currentRun.z2 == regions[x][y][z].z2:
                        regions[x][y][z] = currentRun
                        currentRun.x2 = max(currentRun.x2, x)
                        currentRun.x1 = min(currentRun.x1, regions[x][y][z].x1, x)
                    else:
                        currentRun = regions[x][y][z]

        

        self.regions = regions
            

            
                
            

    def get_place_commands(self, offsetX, offsetY, offsetZ):
        handledRegions = []
        commands = []
        regions = self.regions
        for x in range(0, self.width):
            for y in range(0, self.height):
                for z in range(0, self.depth):
                    if regions[x][y][z] in handledRegions:
                        continue
                    else:
                        handledRegions.append(regions[x][y][z])
                        commands.append(
                            fill_command(offsetX + regions[x][y][z].x1, offsetY + regions[x][y][z].y1, offsetZ + regions[x][y][z].z1, offsetX + regions[x][y][z].x2, offsetY + regions[x][y][z].y2, offsetZ + regions[x][y][z].z2, regions[x][y][z].id))
        return commands

def PlaceableFromBlory(data):
    with open("structures/"+data, 'rb') as f:
        f.read(4) #protocol, discard lol
        f.read(int.from_bytes(f.read(4), "little")) # minecraft version, like i care
        width = int.from_bytes(f.read(4), "little", signed=True)
        height = int.from_bytes(f.read(4), "little", signed=True)
        depth = int.from_bytes(f.read(4), "little", signed=True)
        width = abs(width)
        depth = abs(depth)
        assert(height > 0)
        blockPalleteLength = int.from_bytes(f.read(4), "little")

        pallet = []
        i = 0
        while i < blockPalleteLength:
            lenn = int.from_bytes(f.read(4), "little")
            currentStr = f.read(lenn).decode()


            currentStr = currentStr.replace("dark_oak_stairs", "DOSPLACEHOLDER")
            currentStr = currentStr.replace("tinted_glass", "TGPLACEHOLDER")
            currentStr = currentStr.replace("dark_oak_door", "DODPLACEHOLDER")


            currentStr = currentStr.replace("light_gray_concrete", TEMPLATEBLOCK.WALL2)
            currentStr = currentStr.replace("white_concrete", TEMPLATEBLOCK.WALL1)
            currentStr = currentStr.replace("red_concrete", TEMPLATEBLOCK.ROOF)
            currentStr = currentStr.replace("glass", TEMPLATEBLOCK.GLASS)
            currentStr = currentStr.replace("gray_concrete", TEMPLATEBLOCK.FLOOR1)
            currentStr = currentStr.replace("oak_stairs", TEMPLATEBLOCK.STAIRS)
            currentStr = currentStr.replace("oak_door", TEMPLATEBLOCK.DOOR1)
            currentStr = currentStr.replace("red_bed", TEMPLATEBLOCK.BED1)
            currentStr = currentStr.replace("spruce_log[axis=y]", TEMPLATEBLOCK.LOGY)
            currentStr = currentStr.replace("sponge", TEMPLATEBLOCK.WOOL1)

            currentStr = currentStr.replace("DOSPLACEHOLDER", "dark_oak_stairs")
            currentStr = currentStr.replace("TGPLACEHOLDER", "tinted_glass")
            currentStr = currentStr.replace("DODPLACEHOLDER", "dark_oak_door")

            pallet.append(currentStr)

            i += 4 + lenn          

        blocks = [[[None for k in range(depth)] for j in range(height)] for ii in range(width)]
        x = 0
        y = 0
        z = 0
        numPizzas = int.from_bytes(f.read(4), "little") #block run len
        # print(numPizzas / 4, self.width * self.height * self.depth)
        # print(self.pallet)
        for _ in range(int(numPizzas / 4)):
            assert(x != self.width)

            b = f.read(4)
            
            
            blocks[x][y][z] = pallet[int.from_bytes(b, "little")]

            z += 1
            if z == depth:
                z = 0
                y += 1
                if y == height:
                    y = 0
                    x += 1

        return Placeable(blocks)

class Structure:
    def __init__(self, bottoms: list[Placeable], tops: list[Placeable], middles: list[Placeable]):
        self.bottoms = bottoms
        self.tops = tops
        self.middles = middles

        maxWidth = 0  
        maxDepth = 0

        for arr in [self.bottoms, self.tops, self.middles]:
            for v in arr:
                maxWidth = max(maxWidth, v.width)
                maxDepth = max(maxDepth, v.depth)

        self.width = maxWidth
        self.depth = maxDepth
        self.chunkWidth = math.ceil(self.width/16)
        self.chunkDepth = math.ceil(self.depth/16)

        # if self.chunkWidth > 1 or self.chunkDepth > 1:
        #     print("YOOOOO")

        
    def get_place_commands(self, offsetX, offsetY, offsetZ):
        currentH = offsetY
        cmds = []

        

        bottom = random.choice(self.bottoms)
        cmds.extend(bottom.get_place_commands(offsetX, currentH, offsetZ))
        currentH += bottom.height

        
        numFloors = random.randint(1, 4)
        if random.random() > 0.8:
            numFloors *= random.randint(2, 4)
        for i in range(numFloors):
            middle = random.choice(self.middles)
            cmds.extend(middle.get_place_commands(offsetX, currentH, offsetZ))
            currentH += middle.height
            

        top = random.choice(self.tops)
        cmds.extend(top.get_place_commands(offsetX, currentH, offsetZ))
        currentH += top.height

        newW = random.choice(["bricks", "terracotta", "yellow_terracotta", "light_blue_terracotta", "iron_block", "white_concrete", "stone", "stone_bricks"])
        newW2 = random.choice(["bricks", "terracotta", "yellow_terracotta", "light_blue_terracotta", "iron_block", "white_concrete", "stone", "stone_bricks"])
        newR = random.choice(["clay", "cyan_terracotta", "stone"])
        newG = random.choice(["glass", "glass", "light_gray_stained_glass", "gray_stained_glass", "black_stained_glass"])
        newF = random.choice(["cyan_terracotta", "cyan_wool", "red_wool", "blue_wool", "light_blue_wool", "orange_wool", "oak_planks", "quartz_block", "white_wool", "spruce_planks", "jungle_planks", "dark_oak_planks", "gray_concrete", "terracotta"])
        newL = random.choice(["oak_log", "spruce_log", "lapis_block"])
        newB = random.choice(["red_bed"])
        newD = random.choice(["oak_door", "dark_oak_door"])
        newS = random.choice(["oak_stairs", "spruce_stairs", "dark_oak_stairs", "birch_stairs", "quartz_stairs"])
        newWool = random.choice(["white_wool", "red_wool", "lime_wool", "blue_wool", "yellow_wool", "orange_wool"])

        newCmds = []
        for cmd in cmds:
            cmd = cmd.replace(str(TEMPLATEBLOCK.WALL1), newW)
            cmd = cmd.replace(str(TEMPLATEBLOCK.WALL2), newW2)
            cmd = cmd.replace(str(TEMPLATEBLOCK.ROOF1), newR)
            cmd = cmd.replace(str(TEMPLATEBLOCK.GLASS), newG)
            cmd = cmd.replace(str(TEMPLATEBLOCK.FLOOR1), newF)
            cmd = cmd.replace(str(TEMPLATEBLOCK.STAIRS), newS)
            cmd = cmd.replace(str(TEMPLATEBLOCK.BED1), newB)
            cmd = cmd.replace(str(TEMPLATEBLOCK.DOOR1), newD)
            cmd = cmd.replace(str(TEMPLATEBLOCK.LOGY), newL)
            cmd = cmd.replace(str(TEMPLATEBLOCK.WOOL1), newWool)
            newCmds.append(cmd)

        return newCmds
    
# define structure types       
EAST_FACING_STRUCTURES = [ # as in, go on the east side of a road. so not really east facing
    Structure([Placeable("store1_1x1_bottom_1_east.blory")], [Placeable("store1_1x1_top_1_east.blory")], [Placeable("store1_1x1_middle_1_east.blory")]),
    Structure([Placeable("store2_1x1_bottom_1_east.blory")], [Placeable("store2_1x1_top_1_east.blory"), Placeable("store2_1x1_top_2_east.blory")], [Placeable("store2_1x1_middle_1_east.blory")]),
    Structure([Placeable("dealer1_1x1_bottom_1_east.blory")], [Placeable("dealer1_1x1_top_1_east.blory")], [Placeable("dealer1_1x1_middle_1_east.blory")]),
    Structure([Placeable("office1_2x1_bottom_1_east.blory")], [Placeable("office1_2x1_top_1_east.blory")], [Placeable("office1_2x1_middle_1_east.blory"), Placeable("office1_2x1_middle_2_east.blory")])
]
SOUTH_FACING_STRUCTURES = [
    Structure([Placeable("office1_2x1_bottom_1_south.blory")], [Placeable("office1_2x1_top_1_south.blory")], [Placeable("office1_2x1_middle_1_south.blory"), Placeable("office1_2x1_middle_2_south.blory")]),
    Structure([Placeable("store1_1x1_bottom_1_south.blory")], [Placeable("store1_1x1_top_1_south.blory")], [Placeable("store1_1x1_middle_1_south.blory")]),
    Structure([Placeable("store2_1x1_bottom_1_south.blory")], [Placeable("store2_1x1_top_1_south.blory"), Placeable("store2_1x1_top_2_south.blory")], [Placeable("store2_1x1_middle_1_south.blory")]),
    # Structure([Placeable("dealer1_1x1_bottom_1_south.blory")], [Placeable("dealer1_1x1_top_1_south.blory")], [Placeable("dealer1_1x1_middle_1_south.blory")])
]
WEST_FACING_STRUCTURES = [
    Structure([Placeable("office1_2x1_bottom_1_west.blory")], [Placeable("office1_2x1_top_1_west.blory")], [Placeable("office1_2x1_middle_1_west.blory"), Placeable("office1_2x1_middle_2_west.blory")]),
    Structure([Placeable("store1_1x1_bottom_1_west.blory")], [Placeable("store1_1x1_top_1_west.blory")], [Placeable("store1_1x1_middle_1_west.blory")]),
    Structure([Placeable("store2_1x1_bottom_1_west.blory")], [Placeable("store2_1x1_top_1_west.blory"), Placeable("store2_1x1_top_2_west.blory")], [Placeable("store2_1x1_middle_1_west.blory")]),
    Structure([Placeable("dealer1_1x1_bottom_1_west.blory")], [Placeable("dealer1_1x1_top_1_west.blory")], [Placeable("dealer1_1x1_middle_1_west.blory")])
]
NORTH_FACING_STRUCTURES = [ 
    Structure([Placeable("office1_2x1_bottom_1_north.blory")], [Placeable("office1_2x1_top_1_north.blory")], [Placeable("office1_2x1_middle_1_north.blory"), Placeable("office1_2x1_middle_2_north.blory")]),
    Structure([Placeable("store1_1x1_bottom_1_north.blory")], [Placeable("store1_1x1_top_1_north.blory")], [Placeable("store1_1x1_middle_1_north.blory")]),
    Structure([Placeable("store2_1x1_bottom_1_north.blory")], [Placeable("store2_1x1_top_1_north.blory"), Placeable("store2_1x1_top_2_north.blory")], [Placeable("store2_1x1_middle_1_north.blory")]),
    # Structure([Placeable("dealer1_1x1_bottom_1_north.blory")], [Placeable("dealer1_1x1_top_1_north.blory")], [Placeable("dealer1_1x1_middle_1_north.blory")])
]