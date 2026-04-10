import json
import levels
import sys
import os
import time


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
            data[code]['time_taken'] = ""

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


def showLevelState(level, start_time, end_time):
    time_string = calculateTime(start_time, end_time)[1]
    title = f" Time: {time_string} "
    print(f"{title:=^40}")
    showJars(level)
    print('='*40)

def showStats():
    levels_list = levels.levels
    with open('database.json', 'r') as f:
        data = json.load(f)
        
        print(f"{'Levels':<10} | {'Score (last)':^12} | {'High Score':^12} | {'Time (last)':^12} | {'Stars (best)':^12}")
        print("-" * 65)
        
        for lvl in levels_list:
            code = lvl['code']
            lScore = data[code]['last_score']
            hScore = data[code]['highest_score']
            stars = data[code]['stars']
            time_taken = data[code]['time_taken']
            star_symbol = "⭐"
            
            if hScore == 0:
                break
                
            print(f"{code:<10} | {lScore:^12} | {hScore:^12} | {time_taken:^12} | {star_symbol*stars:^8}")


def calculateTime(start, end) -> tuple:
    time_taken = round(end - start, 2)
    
    mins, secs = divmod(int(time_taken), 60)
    
    return time_taken, f"{mins}m {secs}s"

def calculateStats(moves, activeLevel, activeLevelCode, time_taken, time_string):
    level_score = 0
    moves_score = (activeLevel['max_moves'] - moves) * 100
    sorted_colors_score = activeLevel['colors'] * 50
    stars_gained = 0
    time_taken = time_taken * 2.5

    if moves <= activeLevel['best_moves'] + 1:
        print("🥇 ⭐⭐⭐ Excellent!")
        stars_gained = 3
    elif moves <= (activeLevel['best_moves'] + activeLevel['max_moves']) // 2:
        print("🥈 ⭐⭐ Great!")
        stars_gained = 2
    else:
        print("🥉 ⭐ Good")
        stars_gained = 1

    print("⏳ Time taken  :", time_string)
    print("🔄 moves_score :", moves_score)
    print("🎨 colors_score:", sorted_colors_score)
    level_score = (moves_score + sorted_colors_score) - time_taken
    level_score = int(level_score)
    if(level_score < 100):
        level_score = 100

    with open('database.json', 'r+') as f:
        data = json.load(f)

        if data[activeLevelCode]["highest_score"] < level_score:
            data[activeLevelCode]["highest_score"] = level_score
            data[activeLevelCode]["time_taken"] = time_string
            data[activeLevelCode]["last_score"] = level_score
            
            if data[activeLevelCode]["stars"] < stars_gained:
                data[activeLevelCode]["stars"] = stars_gained
            
            f.seek(0) 
            json.dump(data, f, indent=4)
            f.truncate()

            return (level_score, True)
        else:
            data[activeLevelCode]["last_score"] = level_score
            data[activeLevelCode]["time_taken"] = time_string
            if data[activeLevelCode]["stars"] < stars_gained:
                data[activeLevelCode]["stars"] = stars_gained
            
            f.seek(0) 
            json.dump(data, f, indent=4)
            f.truncate() 

    return (level_score, False)
    

def main(start_time):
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
    showLevelState(activeLevelJars, start_time, time.time())
    num_of_pours = 0
    max_moves = activeLevel['max_moves']
    while(1):
        if(num_of_pours >= max_moves):
            showResult(ERR, "Out of moves, Try again!")
            return False

        print(f"♟️   Moves: {num_of_pours}/{max_moves}")
        src = int(input(f"✊  Source (0-{NUMBER_OF_JARS-1}): "))
        if(not (src>=0 and src<NUMBER_OF_JARS)):
            showResult(WARN, "Wrong Source Input, Exiting...")
            break

        dst = int(input(f"🫳   Destination (0-{NUMBER_OF_JARS-1}): "))
        if(not (dst>=0 and dst<NUMBER_OF_JARS)):
            showResult(WARN, "Wrong Destination Input, Exiting...")
            break

        if(src==dst):
            showResult(WARN, "You cannot choose same source and destination")

        consColorRange = consecutiveColorRange(activeLevelJars[src], JAR_CAPACITY)
        if(consColorRange <= 0):
            showResult(INFO, "Source Jar is empty, Nothing to pour!")
        else:
            num_of_pours += 1
            for _ in range(consColorRange):
                if(not pourSingleSlot(activeLevelJars[src], activeLevelJars[dst], JAR_CAPACITY)):
                    break
            if(validateLevel(activeLevelJars)):
                end_time = time.time()
                showLevelState(activeLevelJars, start_time, end_time)
                print("🎊 Level completed 🎊")
                time_taken, time_string = calculateTime(start_time, end_time)
                lvl_score, isHighestScore = calculateStats(num_of_pours, activeLevel, activeLevelCode, time_taken, time_string) 
                if(isHighestScore):
                    print(f"🏆 New Highest Score : {lvl_score} 🥳")
                else:
                    print(f"🏆 Final Score : {lvl_score}")
                print("🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉🎉")
                increaseLevel()
                return True

        showLevelState(activeLevelJars, start_time, time.time())


def userChoice() -> int:
    print("========== Options =========")
    print("0. Exit Game")
    print(f"1. Play ({lvl['code'] if (lvl := getCurrentLevel()) else 'Max Level Reached'})")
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
                start_time = time.time()
                main(start_time)
            case 2:
                resetGame()
                sys.exit()
            case 3:
                showStats()
            case _:
                print("❓ Unknown command.")