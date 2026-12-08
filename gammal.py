import buildhat
from gpiozero import DistanceSensor
from time import sleep
 
facing = "up" # "up", "down", "left", "right" - Change when rotating 
map = []
"""
0 = Unknown
1 = Wall/Hole
2 = Safe/Open
3 = Start
4 = Checkpoint
"""
SPD = 50
SPD_NEG = SPD * -1
mot_p = buildhat.MotorPair('D', 'A')
sensor_r = DistanceSensor(5, 12)
sensor_m = DistanceSensor(13, 6)
sensor_l = DistanceSensor(26, 19)
clr = buildhat.ColorSensor('C')
steps = []
def gen_map():
    # Create a mapsize * mapesize grid (Poor formatting past console width, use uneven numbers)
    mapsize = 25
    for i in range(mapsize):
        mapedit = []
        for j in range(mapsize):
            mapedit.append(0)
        map.append(mapedit)
    return {"x":int(len(map)/2), "y":int(len(map)/2)}
def print_as_grid():
    for row in map:
        print(row)
def modify(x, y, val):
    map[y][x] = val
def set_current(val):
    map[pos["x"]][pos["y"]] = val
pos = gen_map()
lcp = pos
set_current(3)

def checksquare():
    if clr.get_color() == "blue": # Check for blue square
        set_current(1)
        sleep(5)
    elif clr.get_color() == "grey": # Check for grey square
        global lcp
        lcp = {"x": pos["x"],"y":pos["y"]}
def rotate(direction):
    global facing
    DEG_TO_ROT = 1650
    match direction:
        case "left":
            mot_p.run_for_degrees(DEG_TO_ROT, SPD, SPD)
            steps.append('L')
            match facing:
                case "up":
                    facing = "left"
                case "down":
                    facing = "right"
                case "left":
                    facing = "down"
                case "right":
                    facing = "up"
        case "right":
            mot_p.run_for_degrees(DEG_TO_ROT, SPD_NEG, SPD_NEG) 
            steps.append('R')
            match facing:
                case "up":
                    facing = "right"
                case "down":
                    facing = "left"
                case "left":
                    facing = "up"
                case "right":
                    facing = "down"
    sleep(2)
def forward():
    DEG_TO_GO = 1250
    DEG_TO_CREEP = 500
    mot_p.run_for_degrees(DEG_TO_CREEP, SPD_NEG, SPD) # Inch forward to check next square
    match facing:
        case "up":
            if clr.get_color() == "black": # Check for black square
                modify(pos["x"], pos["y"]-2, 1)
                mot_p.run_for_degrees(DEG_TO_CREEP, SPD, SPD_NEG)
            else:
                mot_p.run_for_degrees(DEG_TO_GO, SPD_NEG, SPD)
                pos["y"] -= 2  
                steps.append('F') 
        case "down":
            if clr.get_color() == "black":
                modify(pos["x"], pos["y"]+2, 1)
                mot_p.run_for_degrees(DEG_TO_CREEP, SPD, SPD_NEG)
            else:
                mot_p.run_for_degrees(DEG_TO_GO, SPD_NEG, SPD)
                pos["y"] += 2    
                steps.append('F')  
        case "left":
            if clr.get_color() == "black":
                modify(pos["x"]-2, pos["y"], 1)
                mot_p.run_for_degrees(DEG_TO_CREEP, SPD, SPD_NEG)
            else:
                mot_p.run_for_degrees(DEG_TO_GO, SPD_NEG, SPD)
                pos["x"] -= 2    
                steps.append('F')  
        case "right":
            if clr.get_color() == "black":
                modify(pos["x"]+2, pos["y"], 1)
                mot_p.run_for_degrees(DEG_TO_CREEP, SPD, SPD_NEG)
            else:
                mot_p.run_for_degrees(DEG_TO_GO, SPD_NEG, SPD)
                pos["x"] += 2   
                steps.append('F')
    checksquare()   
    sleep(2)
def go_home():
    rotate("left")
    rotate("left")
    steps.pop()
    steps.pop()
    for ins in steps:
        match ins:
            case 'F':
                forward()
                steps.pop()
            case 'L':
                rotate("right")
                steps.pop()
            case 'R':
                rotate("left")
                steps.pop()
    return True

def nav_next():
    wallcount = 0
    print(f"Left: {sensor_l.distance * 100}, right: {sensor_r.distance * 100}, middle: {sensor_m.distance * 100}")
    print(f"I am facing: {facing}")
    if sensor_l.distance * 100 <= 28:
        L_DIST = True
    else:
        L_DIST = False
    if sensor_r.distance * 100 <= 28:
        R_DIST = True
    else:
        R_DIST = False
    if sensor_m.distance * 100 <= 28:
        M_DIST = True
    else:
        M_DIST = False
    input("Awaiting input to continue")
    match facing:
        case "up": 
            if L_DIST: # Left distance <=28 cm
                modify(pos["x"]-1, pos["y"], 1)
                wallcount += 1
            if M_DIST: # Front distance <=28 cm
                modify(pos["x"], pos["y"]-1, 1)
                wallcount += 1
            if R_DIST: # Right distance <=28 cm
                modify(pos["x"]+1, pos["y"], 1)
                wallcount += 1
            if ((map[pos["x"]-2][pos["y"]]) == 0 and not(L_DIST)): # Have we gone left before? and Left distance >= 32cm
                rotate("left")
                modify(pos["x"]-1, pos["y"], 2)
                modify(pos["x"]-2, pos["y"], 2)
                forward()
                return True, True
            elif ((map[pos["x"]][pos["y"]-2]) == 0 and not(M_DIST)): # Have we gone straight before?
                modify(pos["x"], pos["y"]-1, 2)
                modify(pos["x"], pos["y"]-2, 2)
                forward()
                return True, True
            elif ((map[pos["x"]+2][pos["y"]]) == 0 and not(R_DIST)): # Have we gone right before
                rotate("right")
                modify(pos["x"]+1, pos["y"], 2)
                modify(pos["x"]+2, pos["y"], 2)
                forward()
                return True, True
            else:
                match wallcount:
                    case 3: # Check for full dead end (3x1) -> Turn around and go back, do not take photo
                        if map[pos["x"]][pos["y"]+1] == 2:
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable full dead end. This should never happen")
                            return False, False
                    case 2:
                        if map[pos["x"]][pos["y"]-1] == 2: # Check for partial dead end (2x1)--> Go forward after turning around from full dead end
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        elif map[pos["x"]-1][pos["y"]] == 2: # Came from left?
                            rotate("left")
                            forward()
                            return True, False
                        elif map[pos["x"]+1][pos["y"]] == 2: # Came from right?
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable partial dead end. This probably shouldn't happen")
                    case _: # Call go_home function. Check for unexplored routes while returning home.
                        return False, False
        case "down":
            if L_DIST: # Left distance <=28 cm
                modify(pos["x"]+1, pos["y"], 1)
                wallcount += 1
            if M_DIST: # Front distance <=28 cm
                modify(pos["x"], pos["y"]+1, 1)
                wallcount += 1
            if R_DIST: # Right distance <=28 cm
                modify(pos["x"]-1, pos["y"], 1)
                wallcount += 1
            if ((map[pos["x"]+2][pos["y"]] == 0) and (not(L_DIST))): # Have we gone left before? and Left distance >= 32cm
                rotate("left")
                modify(pos["x"]+1, pos["y"], 2)
                modify(pos["x"]+2, pos["y"], 2)
                forward()
                return True, True
            elif ((map[pos["x"]][pos["y"]+2]) == 0 and not(M_DIST)): # Have we gone straight before?
                modify(pos["x"], pos["y"]+1, 2)
                modify(pos["x"], pos["y"]+2, 2)
                forward()
                return True, True
            elif ((map[pos["x"]-2][pos["y"]]) == 0 and not(R_DIST)): # Have we gone right before
                rotate("right")
                modify(pos["x"]-1, pos["y"], 2)
                modify(pos["x"]-2, pos["y"], 2)
                forward()
                return True, True
            else:
                match wallcount:
                    case 3: # Check for full dead end (3x1) -> Turn around and go back, do not take photo
                        if map[pos["x"]][pos["y"]-1] == 2:
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable full dead end. This should never happen")
                            return False, False
                    case 2:
                        if map[pos["x"]][pos["y"]+1] == 2: # Check for partial dead end (2x1)--> Go forward after turning around from full dead end
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        elif map[pos["x"]+1][pos["y"]] == 2: # Came from left?
                            rotate("left")
                            forward()
                            return True, False
                        elif map[pos["x"]-1][pos["y"]] == 2: # Came from right?
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable partial dead end. This probably shouldn't happen")
                    case _: # Call go_home function. Check for unexplored routes while returning home.
                        return False, False
        case "left":
            if L_DIST: # Left distance <=28 cm
                modify(pos["x"], pos["y"]+1, 1)
                wallcount += 1
            if M_DIST: # Front distance <=28 cm
                modify(pos["x"]-1, pos["y"], 1)
                wallcount += 1
            if R_DIST: # Right distance <=28 cm
                modify(pos["x"], pos["y"]-1, 1)
                wallcount += 1
            if ((map[pos["x"]][pos["y"]+2]) == 0 and not(L_DIST)): # Have we gone left before? and Left distance >= 32cm
                rotate("left")
                modify(pos["x"], pos["y"]+1, 2)
                modify(pos["x"], pos["y"]+2, 2)
                forward()
                return True, True
            elif ((map[pos["x"]-2][pos["y"]]) == 0 and not(M_DIST)): # Have we gone straight before?
                modify(pos["x"]-2, pos["y"], 2)
                modify(pos["x"]-2, pos["y"], 2)
                forward()
                return True, True
            elif ((map[pos["x"]][pos["y"]-2]) == 0 and not(R_DIST)): # Have we gone right before
                rotate("right")
                modify(pos["x"], pos["y"]-1, 2)
                modify(pos["x"], pos["y"]-2, 2)
                forward()
                return True, True
            else:
                match wallcount:
                    case 3: # Check for full dead end (3x1) -> Turn around and go back, do not take photo
                        if map[pos["x"]+1][pos["y"]] == 2:
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable full dead end. This should never happen")
                            return False, False
                    case 2:
                        if map[pos["x"]-1][pos["y"]] == 2: # Check for partial dead end (2x1)--> Go forward after turning around from full dead end
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        elif map[pos["x"]][pos["y"]+1] == 2: # Came from left?
                            rotate("left")
                            forward()
                            return True, False
                        elif map[pos["x"]][pos["y"]-1] == 2: # Came from right?
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable partial dead end. This probably shouldn't happen")
                    case _: # Call go_home function. Check for unexplored routes while returning home.
                        return False, False
        case "right":
            if L_DIST: # Left distance <=28 cm
                modify(pos["x"], pos["y"]-1, 1)
                wallcount += 1
            if M_DIST: # Front distance <=28 cm
                modify(pos["x"]+1, pos["y"], 1)
                wallcount += 1
            if R_DIST: # Right distance <=28 cm
                modify(pos["x"], pos["y"]+1, 1)
                wallcount += 1
            if ((map[pos["x"]-2][pos["y"]]) == 0 and not(L_DIST)): # Have we gone left before? and Left distance >= 32cm
                rotate("left")
                modify(pos["x"], pos["y"]-1, 2)
                modify(pos["x"], pos["y"]-2, 2)
                forward()
                return True, True
            elif ((map[pos["x"]+2][pos["y"]]) == 0 and not(M_DIST)): # Have we gone straight before?
                modify(pos["x"]+1, pos["y"], 2)
                modify(pos["x"]+2, pos["y"], 2)
                forward()
                return True, True
            elif ((map[pos["x"]][pos["y"]+1]) == 0 and not(R_DIST)): # Have we gone right before
                rotate("right")
                modify(pos["x"], pos["y"]+1, 2)
                modify(pos["x"], pos["y"]+2, 2)
                forward()
                return True, True
            else:
                match wallcount:
                    case 3: # Check for full dead end (3x1) -> Turn around and go back, do not take photo
                        if map[pos["x"]-1][pos["y"]] == 2:
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable full dead end. This should never happen")
                            return False, False
                    case 2:
                        if map[pos["x"]+1][pos["y"]+1] == 2: # Check for partial dead end (2x1)--> Go forward after turning around from full dead end
                            rotate("right")
                            rotate("right")
                            forward()
                            return True, False
                        elif map[pos["x"]-1][pos["y"]-1] == 2: # Came from right?
                            rotate("left")
                            forward()
                            return True, False
                        elif map[pos["x"]+1][pos["y"]+1] == 2: # Came from right?
                            rotate("right")
                            forward()
                            return True, False
                        else:
                            print("Error: Unresolvable partial dead end. This probably shouldn't happen")
                    case _: # Call go_home function. Check for unexplored routes while returning home.
                        return False, False
