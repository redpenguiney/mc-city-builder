import math
import random
from structure import *
from collections import defaultdict

MAP_SIZE_X = 16
MAP_SIZE_Z = 16
MAP_ORIGIN_X = math.floor(9000/16)*16
MAP_ORIGIN_Z = math.floor(5000/16)*16
GROUND_LEVEL = -12  # your y-coordinate when you are on the ground

EMPTY = " "
WIDE_ROAD = "R"
ROAD = "r"
WEST_BUILDING = "v"
EAST_BUILDING = "^"
NORTH_BUILDING = "<"
SOUTH_BUILDING = ">"

# index by chunkX and then chunkZ
CHUNK_CONTENTS = []

DISTRICT_CITY = 0

def get_tp_command(x, z):
    return "teleport @s " + str(x) + " " + str(GROUND_LEVEL+100) + " " + str(z)

class StructurePlacement:
    def __init__(self, structure, x, z):
        self.structure = structure
        self.x = x
        self.z = z

    def get_commands(self):
        commands = [get_tp_command(self.x * 16 + MAP_ORIGIN_X, self.z * 16 + MAP_ORIGIN_Z)]
        commands.extend(self.structure.get_place_commands(self.x * 16 + MAP_ORIGIN_X, GROUND_LEVEL, self.z * 16 + MAP_ORIGIN_Z))
        return commands

#x2/z2 are excluded
class CityBlock:
    def __init__(self, chunkX1, chunkX2, chunkZ1, chunkZ2):
        self.x1 = chunkX1
        self.x2 = chunkX2
        self.z1 = chunkZ1
        self.z2 = chunkZ2
        self.district = None
        self.structurePlacements = []

    def get_building_commands(self):
        cmds = []
        for p in self.structurePlacements:
            cmds.extend(p.get_commands())

        return cmds
    
    def shortest_side(self):
        return min(self.x2 - self.x1, self.z2 - self.z1)

    def longest_side(self):
        return min(self.x2 - self.x1, self.z2 - self.z1)


    def long_side_is_x(self):
        return self.x2 - self.x1 > self.z2 - self.z1

    def subdivide(self):
        global CHUNK_CONTENTS

        split_point = math.floor(self.longest_side()/2)
        split_on_z = self.long_side_is_x()
        if self.shortest_side() > 4 and random.random() > 0.8:
            split_point = math.floor(self.shortest_side()/2)
            split_on_z = not self.long_side_is_x()

        # print(split_on_z, split_point, self.x1, self.x2, self.z1, self.z2)
    
        if split_on_z:
            splitX = split_point + self.x1
            for z in range(self.z1, self.z2):
                CHUNK_CONTENTS[splitX][z] = ROAD
            return [CityBlock(self.x1, splitX, self.z1, self.z2), CityBlock(splitX+1, self.x2, self.z1, self.z2)]
        else:
            splitZ = split_point + self.z1
            for x in range(self.x1, self.x2):
                CHUNK_CONTENTS[x][splitZ] = ROAD
            return [CityBlock(self.x1, self.x2, self.z1, splitZ), CityBlock(self.x1, self.x2, splitZ+1, self.z2)]

    def place_structures(self):

        global CHUNK_CONTENTS

        MAX_PLACE_ATTEMPTS = 10

        def east():
            for z in range(self.z1, self.z2):
                if CHUNK_CONTENTS[self.x1][z] != EMPTY:
                    continue

                for _ in range(0, MAX_PLACE_ATTEMPTS):
                    structure = random.choice(EAST_FACING_STRUCTURES)

                    structureFits = True

                    for testX in range(self.x1, self.x1 + structure.chunkWidth):
                        for testZ in range(z, z + structure.chunkDepth):
                            if testX < 0 or testZ < 0 or testX >= MAP_SIZE_X or testZ >= MAP_SIZE_Z or CHUNK_CONTENTS[testX][testZ] != EMPTY:
                                structureFits = False
                    
                    if structureFits:
                        for testX in range(self.x1, self.x1 + structure.chunkWidth):
                            for testZ in range(z, z + structure.chunkDepth):
                                CHUNK_CONTENTS[testX][testZ] = EAST_BUILDING
                        self.structurePlacements.append(StructurePlacement(structure, self.x1, z))
                



        def west(): 
            for z in range(self.z1, self.z2):
                if CHUNK_CONTENTS[self.x2-1][z] != EMPTY:
                    continue

                for _ in range(0, MAX_PLACE_ATTEMPTS):
                    structure = random.choice(WEST_FACING_STRUCTURES)

                    structureFits = True

                    for testX in range(self.x2 - structure.chunkWidth, self.x2):
                        for testZ in range(z, z + structure.chunkDepth):
                            if testX < 0 or testZ < 0 or testX >= MAP_SIZE_X or testZ >= MAP_SIZE_Z or CHUNK_CONTENTS[testX][testZ] != EMPTY:
                                structureFits = False
                    
                    if structureFits:
                        for testX in range(self.x2 - structure.chunkWidth, self.x2):
                            for testZ in range(z, z + structure.chunkDepth):
                                CHUNK_CONTENTS[testX][testZ] = WEST_BUILDING
                        self.structurePlacements.append(StructurePlacement(structure, self.x2 - structure.chunkWidth, z))
        def north():
            for x in range(self.x1, self.x2):
                if CHUNK_CONTENTS[x][self.z1] != EMPTY:
                    continue

                for _ in range(0, MAX_PLACE_ATTEMPTS):
                    structure = random.choice(SOUTH_FACING_STRUCTURES)

                    structureFits = True

                    for testX in range(x, x + structure.chunkWidth):
                        for testZ in range(self.z1, self.z1 + structure.chunkDepth):
                            if testX < 0 or testZ < 0 or testX >= MAP_SIZE_X or testZ >= MAP_SIZE_Z or CHUNK_CONTENTS[testX][testZ] != EMPTY:
                                structureFits = False
                    
                    if structureFits:
                        for testX in range(x, x + structure.chunkWidth):
                            for testZ in range(self.z1, self.z1 + structure.chunkDepth):
                                CHUNK_CONTENTS[testX][testZ] = SOUTH_BUILDING
                        self.structurePlacements.append(StructurePlacement(structure, x, self.z1))

        def south():
            for x in range(self.x1, self.x2):
                if CHUNK_CONTENTS[x][self.z2-1] != EMPTY:
                    continue

                for _ in range(0, MAX_PLACE_ATTEMPTS):
                    structure = random.choice(NORTH_FACING_STRUCTURES)

                    structureFits = True

                    for testX in range(x, x + structure.chunkWidth):
                        for testZ in range(self.z2 - structure.chunkDepth, self.z2):
                            if testX < 0 or testZ < 0 or testX >= MAP_SIZE_X or testZ >= MAP_SIZE_Z or CHUNK_CONTENTS[testX][testZ] != EMPTY:
                                structureFits = False
                    
                    if structureFits:
                        for testX in range(x, x + structure.chunkWidth):
                            for testZ in range(self.z2 - structure.chunkDepth, self.z2):
                                CHUNK_CONTENTS[testX][testZ] = NORTH_BUILDING
                        self.structurePlacements.append(StructurePlacement(structure, x, self.z2 - structure.chunkDepth))

        sides = [east, west, north, south]
        random.shuffle(sides)

        for s in sides:
            s()

def build_main_roads():
    global CHUNK_CONTENTS

    xCoordsWithMainRoads = set()
    # xCoordsWithMainRoads.add(0)
    # xCoordsWithMainRoads.add(1)

    MIN_DIST = 8
    ROAD_CHANCE = 0.8

    def CheckX(x):
        for i in range(MIN_DIST):
            if (x-i) in xCoordsWithMainRoads:
                return False
        return True
    
    for x in range(0, MAP_SIZE_X):
        if x > MIN_DIST - 1 and x < MAP_SIZE_X - 1 and CheckX(x) and random.random() > ROAD_CHANCE:
            xCoordsWithMainRoads.add(x)
            xCoordsWithMainRoads.add(x+1)

    zCoordsWithMainRoads = set()
    # zCoordsWithMainRoads.add(0)
    # zCoordsWithMainRoads.add(1)

    def CheckZ(z):
        for i in range(MIN_DIST):
            if (z-i) in zCoordsWithMainRoads:
                return False
        return True

    for z in range(0, MAP_SIZE_Z):
        if z > 3 and z < MAP_SIZE_Z - 1 and CheckZ(z) and random.random() > ROAD_CHANCE:
            zCoordsWithMainRoads.add(z)
            zCoordsWithMainRoads.add(z+1)


    for x in xCoordsWithMainRoads:

        for z in range(0, MAP_SIZE_Z):
            CHUNK_CONTENTS[x][z] = WIDE_ROAD

    for x in range(0, MAP_SIZE_X):
        for z in zCoordsWithMainRoads:
            CHUNK_CONTENTS[x][z] = WIDE_ROAD

def collect_city_blocks():
    global CHUNK_CONTENTS

    cityblocks = []

    for x in range(0, MAP_SIZE_X):
        for z in range(0, MAP_SIZE_Z):

            if CHUNK_CONTENTS[x][z] == EMPTY and (x == 0 or CHUNK_CONTENTS[x-1][z] != EMPTY) and (z == 0 or CHUNK_CONTENTS[x][z-1] != EMPTY):
                endX = x
                while endX < MAP_SIZE_X and CHUNK_CONTENTS[endX][z] == EMPTY:
                    endX += 1
                endZ = z
                while endZ < MAP_SIZE_Z and CHUNK_CONTENTS[x][endZ] == EMPTY:
                    endZ += 1
                cityblocks.append(CityBlock(x, endX, z, endZ))

    return cityblocks

def get_road_cmds(x, z):
    cmds = []

    # road surface
    cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL - 1) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL - 1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:cyan_terracotta ")

    this = CHUNK_CONTENTS[x][z]
    adjacent_tiles = [[EMPTY, this, EMPTY],[EMPTY, this, EMPTY],[EMPTY, this, EMPTY]]
    for cx in range(x-1, x+2):
        for cz in range(z-1, z+2):
            if cx >= 0 and cx < MAP_SIZE_X and cz >= 0 and cz < MAP_SIZE_Z:
                adjacent_tiles[cx-x+1][cz-z+1] = CHUNK_CONTENTS[cx-x+1][cz-z+1]

    # sidewalk corners
    if adjacent_tiles[0][0] != ROAD and adjacent_tiles[0][0] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 1) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 1) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[2][0] != ROAD and adjacent_tiles[2][0] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 14) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 1) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[0][2] != ROAD and adjacent_tiles[0][2] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 14) + " " + str(MAP_ORIGIN_X + x * 16 + 1) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[2][2] != ROAD and adjacent_tiles[2][2] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 14) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 14) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:smooth_stone_slab ")
    
    # sidewalk straights
    if adjacent_tiles[0][1] != ROAD and adjacent_tiles[0][1] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 1) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[2][1] != ROAD and adjacent_tiles[2][1] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 14) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[1][0] != ROAD and adjacent_tiles[1][0] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 1) + " minecraft:smooth_stone_slab ")
    if adjacent_tiles[1][2] != ROAD and adjacent_tiles[1][2] != WIDE_ROAD:
        cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 14) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:smooth_stone_slab ")


    numCorners = 0
    if adjacent_tiles[0][0] != ROAD and adjacent_tiles[0][0] != WIDE_ROAD:
        numCorners+=1
    if adjacent_tiles[2][0] != ROAD and adjacent_tiles[2][0] != WIDE_ROAD:
        numCorners+=1
    if adjacent_tiles[0][2] != ROAD and adjacent_tiles[0][2] != WIDE_ROAD:
        numCorners+=1
    if adjacent_tiles[2][2] != ROAD and adjacent_tiles[2][2] != WIDE_ROAD:
        numCorners+=1

    if this == WIDE_ROAD and numCorners != 1:
        # wide road lines
        if adjacent_tiles[2][1] == WIDE_ROAD:
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 8) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 2) + " " + str(MAP_ORIGIN_X + x * 16 + 8) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 5) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 8) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 10) + " " + str(MAP_ORIGIN_X + x * 16 + 8) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 13) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:yellow_terracotta ")

        if adjacent_tiles[0][1] == WIDE_ROAD:
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 7) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 2) + " " + str(MAP_ORIGIN_X + x * 16 + 7) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 5) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 7) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 10) + " " + str(MAP_ORIGIN_X + x * 16 + 7) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 13) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:yellow_terracotta ")
        
        if adjacent_tiles[1][2] == WIDE_ROAD:
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 2) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 8) + " " + str(MAP_ORIGIN_X + x * 16 + 5) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 8) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 10) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 8) + " " + str(MAP_ORIGIN_X + x * 16 + 13) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 8) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:yellow_terracotta ")

        if adjacent_tiles[1][0] == WIDE_ROAD:
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 2) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 7) + " " + str(MAP_ORIGIN_X + x * 16 + 5) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 7) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16 + 10) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 7) + " " + str(MAP_ORIGIN_X + x * 16 + 13) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16 + 7) + " minecraft:white_concrete ")
            cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL-1) + " " + str(MAP_ORIGIN_Z + z * 16) + " minecraft:yellow_terracotta ")

    return cmds

def clear_existing_output():
    import os
    try:
        for i in range(0, 1000):
            os.remove("output/citygen" + str(i) + ".mcfunction") 
    except:
        pass

    try:
        os.remove("output/citygen.zip") # TODO
    except:
        pass 

def make_output_zip(file_paths):
    import zipfile

    outPath = "output/citygen.zip"

    i = 0
    zf = zipfile.ZipFile(outPath, mode="w")
    for path in file_paths:
        zf.write(path, "citygen"+str(i)+".mcfunction", compress_type=zipfile.ZIP_DEFLATED)
        i+=1

    zf.close()

def main():

    global CHUNK_CONTENTS
    for x in range(0, MAP_SIZE_X):
        CHUNK_CONTENTS.append([" "]*MAP_SIZE_Z)

    build_main_roads()
    
    cityblocks = collect_city_blocks()

    # recursively subdivide city blocks
    while True:
        # find biggest city block
        biggest = cityblocks[0]
        for b in cityblocks:
            if b.longest_side() > biggest.longest_side():
                biggest = b

        if biggest.longest_side() > 4:
            cityblocks.remove(biggest)
            cityblocks.extend(biggest.subdivide())
        else:
            break

    # assign city block district types
    for b in cityblocks:
        b.district = DISTRICT_CITY

    # place buildings
    structures_to_place = []
    for b in cityblocks:
        b.place_structures()

    # extract minecraft commands
    cmds = []

    # TODO: find way to make players next to roads when their fill commands occur; divide into sections that each fit in render distance and give terrain private mcfunctions? 
    for x in range(0, MAP_SIZE_X):
        for z in range(0, MAP_SIZE_Z):
            if CHUNK_CONTENTS[x][z] == EMPTY:                
                cmds.append("fill " + str(MAP_ORIGIN_X + x * 16) + " " + str(GROUND_LEVEL - 1) + " " + str(MAP_ORIGIN_Z + z * 16) + " " + str(MAP_ORIGIN_X + x * 16 + 15) + " " + str(GROUND_LEVEL - 1) + " " + str(MAP_ORIGIN_Z + z * 16 + 15) + " minecraft:coarse_dirt ")
            elif CHUNK_CONTENTS[x][z] == ROAD or CHUNK_CONTENTS[x][z] == WIDE_ROAD:
                cmds.extend(get_road_cmds(x, z))

    for b in cityblocks:
        cmds.extend(b.get_building_commands())
    

    # write to file(s)
    clear_existing_output()

    CMDS_PER_MCFUNCTION_FILE = 5000
    nFiles = 0
    numDone = 0
    i = 0
    filePaths = []
    while True:
        filePath = "output/citygen" + str(nFiles) + ".mcfunction"
        with open(file=filePath, mode="w") as foo:
            while i < len(cmds) and numDone < CMDS_PER_MCFUNCTION_FILE:
                foo.write(cmds[i] + "\n")
                numDone += 1
                i += 1
            numDone = 0
            nFiles += 1
        
        filePaths.append(filePath)

        if i == len(cmds):
            break

    make_output_zip(filePaths)

main()

for xarr in CHUNK_CONTENTS:
    print(xarr)
print("MAP PREVIEW ABOVE ^")
print("Commands written to .mcfunction files in output/")