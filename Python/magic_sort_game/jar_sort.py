import json
import levels
import sys
import os


SUCCESS = 3
INFO = 2
WARN = 1
ERR  = 0


def restart_game():
    print("🔄 Restarting game...")
    os.execv(sys.executable, ['python3'] + sys.argv)


def getCurrentLevel() -> dict:
    with open('database.json', 'r') as f:
        data = json.load(f)
        currentLevel = data["currentLevel"]
        global currentLevelNum
        currentLevelNum = data["currentLevel"]
        try:
            lvl_dict = levels.levels[currentLevel-1]
            return lvl_dict
        except IndexError:
            print(" 🥳  Congratulations, Game completed!  🥳 ")
            showStats()
            return None
        
    
def increaseLevel():
    with open('database.json', 'r+') as f:
        data = json.load(f)
        data["currentLevel"] += 1

        f.seek(0) 
        json.dump(data, f, indent=4)
        f.truncate()

def resetGame():
    with open('database.json', 'r+') as f:
        data = json.load(f)
        data["currentLevel"] = 1

        levels_list = levels.levels
        for lvl in levels_list:
            code = lvl['code']
            data[code]['last_score'] = 0
            data[code]['highest_score'] = 0
            data[code]['stars'] = 0

        f.seek(0) 
        json.dump(data, f, indent=4)
        f.truncate()

        print("Game Reset Successful!")

def buildLevel(lvl) -> bool:
    jar_size = len(lvl[0]) 
    colors_dict = {}
    for jar in lvl:
        if(len(jar) != jar_size):
            showResult(ERR, "⚙️  Build failure: Uneven jar size found!")
            return False

        for color in jar:
            if color != "  ":
                if color in colors_dict:
                    colors_dict[color] += 1
                else:
                    colors_dict[color] = 1
    all_colors_equal = len(set(colors_dict.values())) <= 1
    global num_of_colors
    num_of_colors = len(list(colors_dict.keys()))
    if(all_colors_equal):
        showResult(SUCCESS, f"⚙️  Build successful : Level {currentLevelNum}")
    else:
        showResult(ERR, "⚙️  Build failure: Uneven jar size found!")
    return all_colors_equal


def validateSingleJar(jar):
    base = jar[0]
    for item in jar:
        if item != base:
            return False
    return True


def validateLevel(level):
    for jar in level:
        base = jar[0]
        for color in jar:
            if color != base:
                return False
    return True


def isJarEmpty(jar, jar_capacity):
    for i in range(jar_capacity):
        if jar[i] != "  ":
            return False
    return True


def isJarFull(jar, jar_capacity):
    for i in range(jar_capacity):
        if jar[i] == "  ":
            return False
    return True


def pourSingleSlot(src, dst, jar_capacity) -> bool:

    if(isJarEmpty(src, jar_capacity)):
        showResult(WARN, "Source Jar is empty, Cannot pour")
        return False

    pouring_color = -1
    for i in range(jar_capacity):
        if src[i] != "  ":
            pouring_color = src[i]
            showResult(INFO, f"🫗  Pouring Color {pouring_color}...")
            if(isJarFull(dst, jar_capacity)):
                showResult(INFO, "Destination Jar is full, Cannot pour")
                return False
            elif(isJarEmpty(dst, jar_capacity)):
                showResult(SUCCESS, f"🫗  Color {src[i]} Poured...")
                dst[jar_capacity-1] = src[i]
                src[i] = "  "
                return True
            else:
                dstLastColor = -1
                for j in range(jar_capacity-1,-1,-1):
                    if dst[j] != "  ":
                        dstLastColor = dst[j]
                    else:
                        if dstLastColor == src[i]:
                            showResult(SUCCESS, f"🫗 Color {src[i]} Poured...")
                            dst[j] = src[i]
                            src[i] = "  "
                            return True
                        else:
                            showResult(INFO, "Not a matching color, Cannot pour")
                            return False
            return False


def consecutiveColorRange(jar, jar_capacity) -> int:
    count = 0
    pourable_color = -1
    for i in range(jar_capacity):
        if(jar[i] != "  " and pourable_color == -1):
            pourable_color = jar[i]
    
        if(jar[i] == pourable_color):
            count += 1
        elif(count>0):
            break
    return count


def showResult(feedback, msg):
    print("-----------------------------------------")
    if(feedback==3):
        print("✅ ", msg)
    elif(feedback==2):
        print("ℹ️ ", msg)
    elif(feedback==1):
        print("⚠️ ", msg)
    else:
        print("❌ ", msg)
    print("-----------------------------------------")


def showJar(jar, jar_count):
    print(f"jar {jar_count}: [ {' '.join(jar)} ]")

def showJars(level):
    jar_size = len(level[0])
    num_of_jars = len(level)
    count = 0
    print()
    for i in range(jar_size + 2):
        for j in range(num_of_jars):
            if(i == jar_size):
                print(f"\t ---- ",end='')
            elif(i == jar_size+1):
                print(f"\t   {count}  ",end='')
                count += 1
            else:
                print(f"\t| {level[j][i]} |",end='')
        print()


def showLevelState(level):
    print("========== Level State =========")
    showJars(level)
    print("================================")

def showStats():
    levels_list = levels.levels
    with open('database.json', 'r') as f:
        data = json.load(f)
        
        print(f"{'Levels':<10} | {'Last Score':^12} | {'High Score':^12} | {'Stars':^8}")
        print("" + "-" * 50)
        
        for lvl in levels_list:
            code = lvl['code']
            lScore = data[code]['last_score']
            hScore = data[code]['highest_score']
            stars = data[code]['stars']
            star_symbol = "⭐"
            
            if hScore == 0:
                break
                
            print(f"{code:<10} | {lScore:^12} | {hScore:^12} | {star_symbol*stars:^5}")

def calculateStats(moves, activeLevel, activeLevelCode):
    level_score = 0
    moves_score = (activeLevel['max_moves'] - moves) * 100
    sorted_colors_score = activeLevel['colors'] * 50
    stars_gained = 0

    if moves <= activeLevel['best_moves'] + 1:
        print("🥇: ⭐⭐⭐ Excellent!")
        stars_gained = 3
    elif moves <= (activeLevel['best_moves'] + activeLevel['max_moves']) // 2:
        print("🥈: ⭐⭐ Great!")
        stars_gained = 2
    else:
        print("🥉: ⭐ Good")
        stars_gained = 1

    print("🔄 moves_score :", moves_score)
    print("🎨 colors_score:", sorted_colors_score)
    level_score = moves_score + sorted_colors_score

    with open('database.json', 'r+') as f:
        data = json.load(f)

        if data[activeLevelCode]["highest_score"] < level_score:
            data[activeLevelCode]["highest_score"] = level_score
            data[activeLevelCode]["last_score"] = level_score
            
            if data[activeLevelCode]["stars"] < stars_gained:
                data[activeLevelCode]["stars"] = stars_gained
            
            f.seek(0) 
            json.dump(data, f, indent=4)
            f.truncate()

            return (level_score, True)
        else:
            data[activeLevelCode]["last_score"] = level_score
            if data[activeLevelCode]["stars"] < stars_gained:
                data[activeLevelCode]["stars"] = stars_gained
            
            f.seek(0) 
            json.dump(data, f, indent=4)
            f.truncate() 

    return (level_score, False)
    

def main():
    activeLevel = getCurrentLevel()
    if(activeLevel==None):
        sys.exit()
    activeLevelJars = activeLevel['jars']
    activeLevelCode = activeLevel['code']
    JAR_CAPACITY = len(activeLevelJars[0])
    NUMBER_OF_JARS = len(activeLevelJars)

    level_validation = buildLevel(activeLevelJars)
    if(not level_validation):
        return False
    showLevelState(activeLevelJars)
    num_of_pours = 0
    max_moves = activeLevel['max_moves']
    while(1):
        if(num_of_pours >= max_moves):
            showResult(ERR, "Out of moves, Try again!")
            return False

        print(f"♟️   Moves: {num_of_pours}/{max_moves}")
        # src = int(input(f"enter source jar number from 0-{NUMBER_OF_JARS-1}: "))
        src = int(input(f"✊  Source (0-{NUMBER_OF_JARS-1}): "))
        if(not (src>=0 and src<NUMBER_OF_JARS)):
            showResult(WARN, "Wrong Source Input, Exiting...")
            break

        # dst = int(input(f"enter destination jar number from 0-{NUMBER_OF_JARS-1}: "))
        dst = int(input(f"🫳   Destination (0-{NUMBER_OF_JARS-1}): "))
        if(not (dst>=0 and dst<NUMBER_OF_JARS)):
            showResult(WARN, "Wrong Destination Input, Exiting...")
            break

        if(src==dst):
            showResult(WARN, "You cannot choose same source and destination")
            showLevelState(activeLevelJars)
            if(not validateLevel(activeLevelJars)):
                print("Failed")
            else:
                print("Level completed")
            break

        consColorRange = consecutiveColorRange(activeLevelJars[src], JAR_CAPACITY)
        if(consColorRange <= 0):
            showResult(INFO, "Source Jar is empty, Nothing to pour!")
        else:
            num_of_pours += 1
            for _ in range(consColorRange):
                if(not pourSingleSlot(activeLevelJars[src], activeLevelJars[dst], JAR_CAPACITY)):
                    break
            if(validateLevel(activeLevelJars)):
                showLevelState(activeLevelJars)
                print("🎊 Level completed 🎊")
                lvl_score, isHighestScore = calculateStats(num_of_pours, activeLevel, activeLevelCode) 
                if(isHighestScore):
                    print(f"🏆 New Highest Score : {lvl_score} 🥳")
                else:
                    print(f"🏆 Final Score : {lvl_score}")
                print("🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉")
                increaseLevel()
                return True

        showLevelState(activeLevelJars)


def userChoice() -> int:
    print("========== Options =========")
    print("0. Exit Game")
    print("1. Play")
    print("2. Reset Game")
    print("3. Statistics")
    userChoice = int(input(f"Enter your choice: "))
    print("================================")
    return userChoice


if __name__ == "__main__":
    print("🎮 Game is starting...")

    while(1):
        command = userChoice()
        match command:
            case 0:
                print("🚪 Exiting game...")
                sys.exit()
            case 1:
                main()
            case 2:
                resetGame()
                sys.exit()
            case 3:
                showStats()
            case _:
                print("❓ Unknown command.")