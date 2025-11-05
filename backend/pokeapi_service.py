"""
PokeAPI
獲取寶可夢數據
"""

import requests
import json
from typing import Dict, List, Optional
from functools import lru_cache

# PokeAPI 
POKEAPI_BASE = "https://pokeapi.co/api/v2"

POKEMON_NAME_MAP = {

    "pikachu": "皮卡丘",
    "charizard": "噴火龍",
    "blastoise": "水箭龜",
    "venusaur": "妙蛙花",
    "venusaur-mega": "超級妙蛙花",
    "charizard-mega-x": "超級噴火龍X",
    "charizard-mega-y": "超級噴火龍Y",
    "blastoise-mega": "超級水箭龜",
    "bulbasaur": "妙蛙種子",
    "ivysaur": "妙蛙草",
    "charmander": "小火龍",
    "charmeleon": "火恐龍",
    "squirtle": "傑尼龜",
    "wartortle": "卡咪龜",
    "caterpie": "綠毛蟲",
    "metapod": "鐵甲蛹",
    "butterfree": "巴大蝶",
    "weedle": "獨角蟲",
    "kakuna": "鐵殼蛹",
    "beedrill": "大針蜂",
    "pidgey": "波波",
    "pidgeotto": "比比鳥",
    "pidgeot": "大比鳥",
    "rattata": "小拉達",
    "raticate": "拉達",
    "spearow": "烈雀",
    "fearow": "大嘴雀",
    "ekans": "阿柏蛇",
    "arbok": "阿柏怪",
    "pikachu": "皮卡丘",
    "raichu": "雷丘",
    "sandshrew": "穿山鼠",
    "sandslash": "穿山王",
    "nidoran-f": "尼多蘭",
    "nidorina": "尼多娜",
    "nidoqueen": "尼多后",
    "nidoran-m": "尼多朗",
    "nidorino": "尼多力諾",
    "nidoking": "尼多王",
    "clefairy": "皮皮",
    "clefable": "皮可西",
    "vulpix": "六尾",
    "ninetales": "九尾",
    "jigglypuff": "胖丁",
    "wigglytuff": "胖可丁",
    "zubat": "超音蝠",
    "golbat": "大嘴蝠",
    "oddish": "走路草",
    "gloom": "臭臭花",
    "vileplume": "霸王花",
    "paras": "派拉斯",
    "parasect": "派拉斯特",
    "venonat": "毛球",
    "venomoth": "摩魯蛾",
    "diglett": "地鼠",
    "dugtrio": "三地鼠",
    "meowth": "喵喵",
    "persian": "貓老大",
    "psyduck": "可達鴨",
    "golduck": "哥達鴨",
    "mankey": "猴怪",
    "primeape": "火爆猴",
    "growlithe": "卡蒂狗",
    "arcanine": "風速狗",
    "poliwag": "蚊香蝌蚪",
    "poliwhirl": "蚊香君",
    "poliwrath": "蚊香泳士",
    "abra": "凱西",
    "kadabra": "勇基拉",
    "alakazam": "胡地",
    "machop": "腕力",
    "machoke": "豪力",
    "machamp": "怪力",
    "bellsprout": "喇叭芽",
    "weepinbell": "口呆花",
    "victreebel": "大食花",
    "tentacool": "瑪瑙水母",
    "tentacruel": "毒刺水母",
    "geodude": "小拳石",
    "graveler": "隆隆石",
    "golem": "隆隆岩",
    "ponyta": "小火馬",
    "rapidash": "烈焰馬",
    "slowpoke": "呆呆獸",
    "slowbro": "呆殼獸",
    "magnemite": "小磁怪",
    "magneton": "三合一磁怪",
    "farfetchd": "大蔥鴨",
    "doduo": "嘟嘟",
    "dodrio": "嘟嘟利",
    "seel": "小海獅",
    "dewgong": "白海獅",
    "grimer": "臭泥",
    "muk": "臭臭泥",
    "shellder": "大舌貝",
    "cloyster": "刺甲貝",
    "gastly": "鬼斯",
    "haunter": "鬼斯通",
    "gengar": "耿鬼",
    "onix": "大岩蛇",
    "drowzee": "催眠貘",
    "hypno": "引夢貘人",
    "krabby": "大鉗蟹",
    "kingler": "巨鉗蟹",
    "voltorb": "霹靂電球",
    "electrode": "頑皮雷彈",
    "exeggcute": "蛋蛋",
    "exeggutor": "椰蛋樹",
    "cubone": "卡拉卡拉",
    "marowak": "嘎啦嘎啦",
    "hitmonlee": "飛腿郎",
    "hitmonchan": "快拳郎",
    "lickitung": "大舌頭",
    "koffing": "瓦斯彈",
    "weezing": "雙彈瓦斯",
    "rhyhorn": "獨角犀牛",
    "rhydon": "鑽角犀獸",
    "chansey": "吉利蛋",
    "tangela": "蔓藤怪",
    "kangaskhan": "袋獸",
    "horsea": "墨海馬",
    "seadra": "海刺龍",
    "goldeen": "角金魚",
    "seaking": "金魚王",
    "staryu": "海星星",
    "starmie": "寶石海星",
    "mr-mime": "魔牆人偶",
    "scyther": "飛天螳螂",
    "jynx": "迷唇姐",
    "electabuzz": "電擊獸",
    "magmar": "鴨嘴火獸",
    "pinsir": "凱羅斯",
    "tauros": "肯泰羅",
    "magikarp": "鯉魚王",
    "gyarados": "暴鯉龍",
    "lapras": "拉普拉斯",
    "ditto": "百變怪",
    "eevee": "伊布",
    "vaporeon": "水伊布",
    "jolteon": "雷伊布",
    "flareon": "火伊布",
    "porygon": "多邊獸",
    "omanyte": "菊石獸",
    "omastar": "多刺菊石獸",
    "kabuto": "化石盔",
    "kabutops": "鐮刀盔",
    "aerodactyl": "化石翼龍",
    "snorlax": "卡比獸",
    "articuno": "急凍鳥",
    "zapdos": "雷鳥",
    "moltres": "火鳥",
    "dratini": "迷你龍",
    "dragonair": "哈克龍",
    "dragonite": "快龍",
    "mewtwo": "超夢",
    "mew": "夢幻",

    "chikorita": "菊草葉",
    "bayleef": "月桂葉",
    "meganium": "大竺葵",
    "cyndaquil": "火球鼠",
    "quilava": "火岩鼠",
    "typhlosion": "火爆獸",
    "totodile": "小鋸鱷",
    "croconaw": "藍鱷",
    "feraligatr": "大劍鬼",
    "larvitar": "幼基拉斯",
    "pupitar": "沙基拉斯",
    "tyranitar": "班基拉斯",
    "lucario": "路卡利歐",
    "riolu": "利歐路",
}

POKEMON_NAME_MAP_REVERSE = {v: k for k, v in POKEMON_NAME_MAP.items()}

TYPE_NAME_MAP = {
    "normal": "一般",
    "fire": "火",
    "water": "水",
    "electric": "電",
    "grass": "草",
    "ice": "冰",
    "fighting": "格鬥",
    "poison": "毒",
    "ground": "地面",
    "flying": "飛行",
    "psychic": "超能力",
    "bug": "蟲",
    "rock": "岩石",
    "ghost": "幽靈",
    "dragon": "龍",
    "dark": "惡",
    "steel": "鋼",
    "fairy": "妖精",
}

TYPE_NAME_MAP_REVERSE = {v: k for k, v in TYPE_NAME_MAP.items()}

@lru_cache(maxsize=1)
def get_type_effectiveness_data():
    """獲取類型相剋數據"""
 
    return {
        "normal": {"double_damage_to": [], "half_damage_to": ["rock", "steel"], "no_damage_to": ["ghost"]},
        "fire": {"double_damage_to": ["grass", "bug", "steel", "ice"], "half_damage_to": ["fire", "water", "rock", "dragon"], "no_damage_to": []},
        "water": {"double_damage_to": ["fire", "ground", "rock"], "half_damage_to": ["water", "grass", "dragon"], "no_damage_to": []},
        "electric": {"double_damage_to": ["water", "flying"], "half_damage_to": ["electric", "grass", "dragon"], "no_damage_to": ["ground"]},
        "grass": {"double_damage_to": ["water", "ground", "rock"], "half_damage_to": ["fire", "grass", "poison", "flying", "bug", "dragon", "steel"], "no_damage_to": []},
        "ice": {"double_damage_to": ["grass", "ground", "flying", "dragon"], "half_damage_to": ["fire", "water", "ice", "steel"], "no_damage_to": []},
        "fighting": {"double_damage_to": ["normal", "ice", "rock", "dark", "steel"], "half_damage_to": ["poison", "flying", "psychic", "bug", "fairy"], "no_damage_to": ["ghost"]},
        "poison": {"double_damage_to": ["grass", "fairy"], "half_damage_to": ["poison", "ground", "rock", "ghost"], "no_damage_to": ["steel"]},
        "ground": {"double_damage_to": ["fire", "electric", "poison", "rock", "steel"], "half_damage_to": ["grass", "bug"], "no_damage_to": ["flying"]},
        "flying": {"double_damage_to": ["grass", "fighting", "bug"], "half_damage_to": ["electric", "rock", "steel"], "no_damage_to": []},
        "psychic": {"double_damage_to": ["fighting", "poison"], "half_damage_to": ["psychic", "steel"], "no_damage_to": ["dark"]},
        "bug": {"double_damage_to": ["grass", "psychic", "dark"], "half_damage_to": ["fire", "fighting", "poison", "flying", "ghost", "steel", "fairy"], "no_damage_to": []},
        "rock": {"double_damage_to": ["fire", "ice", "flying", "bug"], "half_damage_to": ["fighting", "ground", "steel"], "no_damage_to": []},
        "ghost": {"double_damage_to": ["psychic", "ghost"], "half_damage_to": ["dark"], "no_damage_to": ["normal"]},
        "dragon": {"double_damage_to": ["dragon"], "half_damage_to": ["steel"], "no_damage_to": ["fairy"]},
        "dark": {"double_damage_to": ["psychic", "ghost"], "half_damage_to": ["fighting", "dark", "fairy"], "no_damage_to": []},
        "steel": {"double_damage_to": ["ice", "rock", "fairy"], "half_damage_to": ["fire", "water", "electric", "steel"], "no_damage_to": []},
        "fairy": {"double_damage_to": ["fighting", "dragon", "dark"], "half_damage_to": ["fire", "poison", "steel"], "no_damage_to": []},
    }

def get_pokemon_by_name(name: str) -> Optional[Dict]:
    """Get Pokémon data by name (supports both Chinese and English)"""
    # If input is Chinese, convert to English name
    if name in POKEMON_NAME_MAP_REVERSE:
        english_name = POKEMON_NAME_MAP_REVERSE[name]
        original_name = name  # Keep original for reference
    else:
        english_name = name.lower().replace(" ", "-")
        original_name = POKEMON_NAME_MAP.get(english_name, english_name)  # Use English as original  
    
    try:
        response = requests.get(f"{POKEAPI_BASE}/pokemon/{english_name}", timeout=10)
        if response.status_code == 200:
            data = response.json()
            return parse_pokemon_data(data, original_name)
    except Exception as e:
        print(f"Failed to fetch {name} data from PokeAPI: {e}")
    
    return None

def parse_pokemon_data(data: Dict, original_name: str) -> Dict:
    """解析 PokeAPI 返回的數據"""
    chinese_name = original_name
    for name_entry in data.get("names", []):
        if name_entry.get("language", {}).get("name") == "zh-Hant":
            chinese_name = name_entry.get("name", original_name)
            break
        elif name_entry.get("language", {}).get("name") == "zh-Hans":
            chinese_name = name_entry.get("name", original_name)
            break
    
    types = []
    for type_entry in data.get("types", []):
        type_name = type_entry["type"]["name"]
        # Use English type names
        types.append(type_name)
    
    stats = {}
    for stat_entry in data.get("stats", []):
        stat_name = stat_entry["stat"]["name"]
        stat_value = stat_entry["base_stat"]
        stats[stat_name] = stat_value
    
    moves = []
    for move_entry in data.get("moves", [])[:10]:
        move_name = move_entry["move"]["name"]
        moves.append(move_name)
    
    return {
        "id": data.get("id"),
        "name": data.get("name"),  # Use English name as primary
        "english_name": data.get("name"),
        "chinese_name": chinese_name,  # Keep Chinese name for reference
        "types": types,
        "stats": stats,
        "moves": moves,
        "height": data.get("height") / 10,  
        "weight": data.get("weight") / 10,  
        "sprite": data.get("sprites", {}).get("front_default", ""),
        "sprite_shiny": data.get("sprites", {}).get("front_shiny", ""),
    }

def get_pokemon_list(limit: int = 1000, offset: int = 0) -> List[Dict]:
    """獲取寶可夢列表（優化版本，使用映射表快速轉換）"""
    try:
        response = requests.get(
            f"{POKEAPI_BASE}/pokemon?limit={limit}&offset={offset}",
            timeout=10
        )
        if response.status_code == 200:
            data = response.json()
            results = []
            for idx, pokemon in enumerate(data.get("results", []), start=1):
                pokemon_name = pokemon["name"]
                # Use English name as primary name
                chinese_name = POKEMON_NAME_MAP.get(pokemon_name, pokemon_name)
            
                pokemon_id = offset + idx
                
                results.append({
                    "name": pokemon_name,  # Use English name as primary
                    "english_name": pokemon_name,
                    "chinese_name": chinese_name,  # Keep Chinese name for reference
                    "id": pokemon_id,
                })
            return results
    except Exception as e:
        print(f"Failed to fetch Pokémon list: {e}")

        return [
            {"name": "bulbasaur", "english_name": "bulbasaur", "chinese_name": "妙蛙種子", "id": 1},
            {"name": "charmander", "english_name": "charmander", "chinese_name": "小火龍", "id": 4},
            {"name": "squirtle", "english_name": "squirtle", "chinese_name": "傑尼龜", "id": 7},
            {"name": "pikachu", "english_name": "pikachu", "chinese_name": "皮卡丘", "id": 25},
            {"name": "charizard", "english_name": "charizard", "chinese_name": "噴火龍", "id": 6},
            {"name": "blastoise", "english_name": "blastoise", "chinese_name": "水箭龜", "id": 9},
            {"name": "venusaur", "english_name": "venusaur", "chinese_name": "妙蛙花", "id": 3},
            {"name": "snorlax", "english_name": "snorlax", "chinese_name": "卡比獸", "id": 143},
            {"name": "dragonite", "english_name": "dragonite", "chinese_name": "快龍", "id": 149},
            {"name": "gengar", "english_name": "gengar", "chinese_name": "耿鬼", "id": 94},
            {"name": "gyarados", "english_name": "gyarados", "chinese_name": "暴鯉龍", "id": 20},
            {"name": "tyranitar", "english_name": "tyranitar", "chinese_name": "班基拉斯", "id": 248},
            {"name": "lucario", "english_name": "lucario", "chinese_name": "路卡利歐", "id": 448},
        ]
    
    return []

def calculate_type_effectiveness(attacker_types: List[str], defender_types: List[str]) -> float:
    """計算類型相剋倍率"""
    effectiveness_data = get_type_effectiveness_data()
    total_effectiveness = 1.0
    
    # Convert types to English if needed (for backward compatibility)
    attacker_types_en = [TYPE_NAME_MAP_REVERSE.get(t, t) for t in attacker_types]
    defender_types_en = [TYPE_NAME_MAP_REVERSE.get(t, t) for t in defender_types]
    
    for attacker_type in attacker_types_en:
        if attacker_type not in effectiveness_data:
            continue
        
        type_info = effectiveness_data[attacker_type]
        
        for defender_type in defender_types_en:
            if defender_type in type_info["no_damage_to"]:
                total_effectiveness *= 0
            elif defender_type in type_info["double_damage_to"]:
                total_effectiveness *= 2
            elif defender_type in type_info["half_damage_to"]:
                total_effectiveness *= 0.5
    
    return total_effectiveness

