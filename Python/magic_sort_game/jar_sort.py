import json
import levels
import sys
import time


SUCCESS = 3
INFO = 2
WARN = 1
ERR  = 0
EMPTY = "  "
ENABLE_LOGS = False

def showLog(msg):
    if(ENABLE_LOGS):
        print(f"LOG >> {msg}")

def getCurrentLevelDict() -> dict:
    with open('database.json', 'r') as f:
        data = json.load(f)
        currentLevel = data["currentLevel"]
        try:
            lvl_dict = levels.levels[currentLevel-1]
            return (lvl_dict, currentLevel)
        except IndexError:
            return (None, currentLevel)
    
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

        print("🎚️  Resetting Levels...")
        time.sleep(0.3)
        data["currentLevel"] = 1


        print("💿 Formatting Statistics...")
        time.sleep(0.7)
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

        print("🎲 Game Reset Successful!")

def buildLevel(lvl, lvlNum) -> bool:
    jar_size = len(lvl[0]) 
    colors_dict = {}
    for jar in lvl:
        if(len(jar) != jar_size):
            showResult(ERR, "⚙️  Build failure: Uneven jar size found!")
            return False

        for color in jar:
            if color != EMPTY:
                if color in colors_dict:
                    colors_dict[color] += 1
                else:
                    colors_dict[color] = 1
    all_colors_equal = len(set(colors_dict.values())) <= 1
    if(all_colors_equal):
        showResult(SUCCESS, f"⚙️  Build successful : Level {lvlNum}")
    else:
        showResult(ERR, "⚙️  Build failure: Colors are unevenly distributed!")
    return all_colors_equal


def validateSingleJar(jar):
    base = jar[0]
    for item in jar:
        if item != base:
            return False
    return True


def validateLevel(level):
    for jar in level:
        if isJarEmpty(jar, len(jar)):
            continue

        base = get_top_color(jar, len(jar))
        for color in jar:
            if color != base:
                return False
    return True


def isJarEmpty(jar, jar_capacity):
    for i in range(jar_capacity):
        if jar[i] != EMPTY:
            return False
    return True


def isJarFull(jar, jar_capacity):
    for i in range(jar_capacity):
        if jar[i] == EMPTY:
            return False
    return True


def get_top_index(jar, jar_capacity):
    for i in range(jar_capacity):
        if jar[i] != EMPTY:
            showLog(f"f: get_top_index | i = {i} | returning jar[i] = {jar[i]}")
            return i
    showLog(f"f: get_top_index | returning -1")
    return -1


def get_top_color(jar, jar_capacity):
    idx = get_top_index(jar, jar_capacity)
    return jar[idx] if idx != -1 else None


def get_insert_index(jar, jar_capacity):
    for i in range(jar_capacity - 1, -1, -1):
        if jar[i] == EMPTY:
            showLog(f"f: get_insert_index | i = {i} | returning jar[i] = {jar[i]}")
            return i
    showLog(f"f: get_insert_index | returning -1")
    return -1

def can_pour(src, dst, jar_capacity):
    if isJarEmpty(src, jar_capacity):
        showResult(WARN, "Source Jar is empty, Cannot pour")
        return False

    if isJarFull(dst, jar_capacity):
        showResult(INFO, "Destination Jar is full, Cannot pour")
        return False

    src_color = get_top_color(src, jar_capacity)
    dst_color = get_top_color(dst, jar_capacity)

    showLog(f"f: can_pour | src_color = {src_color}")
    showLog(f"f: can_pour | dst_color = {dst_color}")

    # if destination empty → always allowed
    if dst_color is None:
        return True

    if src_color != dst_color:
        showResult(INFO, "Not a matching color, Cannot pour")
        return False

    return True

def perform_pour(src, dst, jar_capacity):
    src_idx = get_top_index(src, jar_capacity)
    dst_idx = get_insert_index(dst, jar_capacity)

    color = src[src_idx]

    dst[dst_idx] = color
    src[src_idx] = EMPTY

    showResult(SUCCESS, f"🫗 Color {color} Poured...")


def pourSingleSlot(src, dst, jar_capacity) -> bool:
    src_color = get_top_color(src, jar_capacity)

    if src_color is None:
        showResult(WARN, "Source Jar is empty, Cannot pour")
        return False

    showResult(INFO, f"🫗 Pouring Color {src_color}...")

    if not can_pour(src, dst, jar_capacity):
        return False

    perform_pour(src, dst, jar_capacity)
    return True

def consecutiveColorRange(jar, jar_capacity):
    top_idx = get_top_index(jar, jar_capacity)
    if top_idx == -1:
        return 0

    color = jar[top_idx]
    count = 0

    for i in range(top_idx, jar_capacity):
        if jar[i] == color:
            count += 1
        else:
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
        
        print("📠 Fetching Data...")
        time.sleep(0.8)
        
        print(f"{'Levels':<10} | {'Score (last)':^12} | {'High Score':^12} | {'Time (last)':^12} | {'Stars (best)':^12}")
        print("-" * 65)
        
        for lvl in levels_list:
            code = lvl['code']
            lScore = data[code]['last_score']
            hScore = data[code]['highest_score']
            stars = data[code]['stars']
            time_taken = data[code]['time_taken']
            star_symbol = "⭐"
            
            # if high score of any level found as 0, then all the higher levels considered as not yet played, So no stats for them
            if hScore == 0:
                return
                
            print(f"{code:<10} | {lScore:^12} | {hScore:^12} | {time_taken:^12} | {star_symbol*stars:^8}")


def calculateTime(start, end) -> tuple:
    time_taken = round(end - start, 2)
    mins, secs = divmod(int(time_taken), 60)
    return time_taken, f"{mins}m {secs}s"

def calculateStats(moves, activeLevel, activeLevelCode, time_taken, time_string):
    level_score = 0
    moves_score = (activeLevel['max_moves'] - moves) * 100
    sorted_colors_score = activeLevel['colors'] * 50
    optimal_time = activeLevel['optimal_time']
    time_penality = int(time_taken * 0.3)
    stars_gained = 0
    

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
    print("🔄 Moves score :", moves_score)
    print("🎨 Colors score:", sorted_colors_score)

    if(time_taken > optimal_time):
        print(f"🎨 Time penalty: -{time_penality}")
    else:
        time_penality = 0
        print(f"💀 Time penalty: {time_penality}")

    level_score = (moves_score + sorted_colors_score) - time_penality    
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
    
def safe_int_input(prompt):
    try:
        return int(input(prompt))
    except ValueError:
        return None

def main(start_time):
    activeLevel, currentLevelNum = getCurrentLevelDict()
    if(activeLevel==None):
        sys.exit()
    activeLevelJars = activeLevel['jars']
    activeLevelCode = activeLevel['code']
    JAR_CAPACITY = len(activeLevelJars[0])
    NUMBER_OF_JARS = len(activeLevelJars)

    level_validation = buildLevel(activeLevelJars, currentLevelNum)
    if(not level_validation):
        return
    showLevelState(activeLevelJars, start_time, time.time())
    num_of_pours = 0
    max_moves = activeLevel['max_moves']
    while(1):
        if(num_of_pours >= max_moves):
            showResult(ERR, "Out of moves, Try again!")
            return

        print(f"♟️   Moves: {num_of_pours}/{max_moves}")

        src = safe_int_input(f"✊  Source (0-{NUMBER_OF_JARS-1}): ")
        if src is None:
            showResult(WARN, "Invalid source format, Try again!")
            continue
        if(not (src>=0 and src<NUMBER_OF_JARS)):
            showResult(WARN, "Source is out of range, Try again!")
            continue

        dst = safe_int_input(f"🫳   Destination (0-{NUMBER_OF_JARS-1}): ")
        if dst is None:
            showResult(WARN, "Invalid Destination format, Try again!")
            continue
        if(not (dst>=0 and dst<NUMBER_OF_JARS)):
            showResult(WARN, "Destination is out of range, Try again!")
            continue

        if(src==dst):
            showResult(WARN, "You cannot choose same source and destination")
            continue

        consColorRange = consecutiveColorRange(activeLevelJars[src], JAR_CAPACITY)
        if(consColorRange <= 0):
            showResult(INFO, "Source Jar is empty, Nothing to pour!")
        else:
            poured = False
            for _ in range(consColorRange):
                if(not pourSingleSlot(activeLevelJars[src], activeLevelJars[dst], JAR_CAPACITY)):
                    break
                poured = True
            if(poured):
                num_of_pours += 1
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
                lvl = getCurrentLevelDict()[0]
                if lvl is None:
                    print(" 🥳  Congratulations, Game completed!  🥳 ")
                    showStats()
                    sys.exit()
                return

        showLevelState(activeLevelJars, start_time, time.time())


def userChoice() -> int:
    lvl = getCurrentLevelDict()[0]
    print("========== Options =========")
    print("0. Exit Game")
    if lvl is None:
        print("1. Play (Max Level Reached)")
    else:
        print(f"1. Play ({lvl['code']})")
    print("2. Reset Game")
    print("3. Statistics")

    userChoice = int(input("Enter your choice: "))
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