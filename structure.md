啟動步驟：
後端：cd "/Users/xxxx/pokemon ai system"
source venv/bin/activate
cd backend
uvicorn main:app --host 0.0.0.0 --port 3001 --reload
前端：cd "/Users/xxxx/pokemon ai system"
npm run dev

```jsx
// 結構
// - src/App.jsx              // 主應用
// - src/components/ChatMessage.jsx  // 聊天消息
// - src/components/BattleContext.jsx // 對戰設定
// - src/components/PokemonStatsEditor.jsx // 數值編輯

App.jsx              // 主應用
├── ChatMessage.jsx  // 聊天消息
├── BattleContext.jsx // 對戰設定
└── PokemonStatsEditor.jsx // 數值編輯
```

React Hooks

```javascript
// 檔案: src/App.jsx

// 管理
const [messages, setMessages] = useState([...])      // 聊天消息
const [input, setInput] = useState('')               // 輸入框內容
const [isLoading, setIsLoading] = useState(false)    // 載入狀態
const [battleContext, setBattleContext] = useState({ // 對戰上下文
  my_team: [],
  opponent_pokemon: '',
})

useEffect(() => {
  // get寶可夢列表
  axios.get(`${API_BASE}/api/pokemon`)
    .then(res => setPokemonList(res.data.pokemon))
}, [])

// DOM
const messagesEndRef = useRef(null)
useEffect(() => {
  messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
}, [messages])
```

#後端

```python
# 檔案: backend/main.py

# API
GET  /api/pokemon              # 獲取寶可夢列表
GET  /api/pokemon/{name}       # 獲取單個寶可夢詳情
POST /api/analyze              # 分析對戰組合
POST /api/recommend            # 推薦寶可夢
POST /api/chat                 # AI 聊天
```

數據驗證

```python
# 檔案: backend/main.py

from pydantic import BaseModel
from typing import List, Optional

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    battle_context: Optional[dict] = None

class ChatResponse(BaseModel):
    message: str
    recommendations: Optional[dict] = None
```

CORS 配置

```python
# 檔案: backend/main.py

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

ZHIPU AI GLM-3-Turbo

```python
# 檔案: backend/main.py

from zhipuai import ZhipuAI

# 初始化
zhipu_api_key = os.getenv("ZHIPU_API_KEY")
client = ZhipuAI(api_key=zhipu_api_key)

# 調API
response = client.chat.completions.create(
    model="glm-3-turbo",
    messages=messages,
    temperature=0.7,
    max_tokens=500
)
```

系統提示詞構建

```python
# 檔案: backend/main.py (在 chat() 函數中)

system_prompt = f"""你是一個專業的寶可夢對戰顧問。你的任務是幫助玩家在對戰中做出最佳決策。

可用的寶可夢（部分列表）：
{", ".join(available_pokemon[:50])}

屬性相剋知識：
- 火 > 草、蟲、鋼、冰
- 水 > 火、地面、岩石
# ... 更多規則

請根據玩家的問題，提供專業的對戰建議，包括：
1. 推薦派出的寶可夢
2. 屬性相剋分析
3. 對戰策略建議
4. 需要注意的弱點

回答要簡潔、實用，並用繁體中文回答。"""
```

數據流程

用戶操作
↓
React 觸發事件
↓
Axios 發送 HTTP 請求
↓
Vite 轉發到後端
↓
FastAPI 處理請求
↓
返回 JSON
↓
React 更新狀態
↓
UI

後端處理流程

```
接收請求
   ↓
路由匹配
   ↓
數據驗證
   ↓
邏輯處理
   ├─ 檢查緩存
   ├─ 調用外部 API（如需要）
   ├─ 數據處理與轉換
   └─ 計算結果
   ↓
返回 JSON
```

寶可夢數據流程

```
前端請求: GET /api/pokemon/{name}
   ↓
後端接收請求
   ↓
檢查記憶體緩存 (POKEMON_DATA_CACHE)
   ├─ 有 → 直接返回緩存數據
   └─ 無 → 繼續處理
   ↓
名稱轉換（中文 → 英文）
   ↓
調用 PokeAPI: GET https://pokeapi.co/api/v2/pokemon/{english_name}
   ↓
解析 JSON
   ↓
數據轉換與格式化
   - 英文名稱 → 中文名稱
   - 英文屬性 → 中文屬性
   - 提取所需字段
   ↓
存入緩存
   ↓
返回給前端
```

AI 聊天

用戶輸入消息
↓
前端發送 POST /api/chat
{
"messages": [...],
"battle_context": {...}
}
↓
後端接收請求
↓
構建
├─ 系統提示詞
├─ 對戰上下文
└─ 對話歷史
↓
調用 ZHIPU AI API
↓
處理 AI
├─ 提取消息內容
└─ 生成推薦數據
↓
返回 JSON
{
"message": "AI 回應內容",
"recommendations": {...}
}
↓
前端

---

核心算法

1. 屬性相剋計算算法

核心函數

```python
# 檔案: backend/pokeapi_service.py

def calculate_type_effectiveness(attacker_types: List[str], defender_types: List[str]) -> float:
    """計算類型相剋倍率"""
    effectiveness_data = get_type_effectiveness_data()
    total_effectiveness = 1.0

    # 中文轉英文
    attacker_types_en = [TYPE_NAME_MAP_REVERSE.get(t, t) for t in attacker_types]
    defender_types_en = [TYPE_NAME_MAP_REVERSE.get(t, t) for t in defender_types]

    # 遍歷攻擊方的每個屬性
    for attacker_type in attacker_types_en:
        if attacker_type not in effectiveness_data:
            continue

        type_info = effectiveness_data[attacker_type]

        # 對每個防守方屬性計算相剋
        for defender_type in defender_types_en:
            if defender_type in type_info["no_damage_to"]:
                total_effectiveness *= 0      # 無效
            elif defender_type in type_info["double_damage_to"]:
                total_effectiveness *= 2      # 2倍傷害
            elif defender_type in type_info["half_damage_to"]:
                total_effectiveness *= 0.5    # 0.5倍傷害

    return total_effectiveness
```

相剋數據結構

```python
# 檔案: backend/pokeapi_service.py (在 get_type_effectiveness_data() 函數中)

{
    "fire": {
        "double_damage_to": ["grass", "bug", "steel", "ice"],
        "half_damage_to": ["fire", "water", "rock", "dragon"],
        "no_damage_to": []
    },
    # ... 更多屬性
}
```

計算範例

```
攻擊方: 噴火龍（火、飛行）
防守方: 妙蛙種子（草、毒）

計算過程:
1. 火屬性對草屬性: 2倍傷害
2. 火屬性對毒屬性: 1倍傷害（中性）
3. 飛行屬性對草屬性: 2倍傷害
4. 飛行屬性對毒屬性: 1倍傷害（中性）

總倍率 = 2 × 1 × 2 × 1 = 4倍傷害
```

2. ai 推薦算法

```python
# 檔案: backend/main.py

def recommend_best_pokemon(opponent_pokemon: str, my_team: List[str]) -> str:
    """推薦最適合的寶可夢"""
    if not my_team or not isinstance(my_team, list):
        return "請提供您的隊伍"

    best_pokemon = None
    best_score = 0

    # 遍歷隊伍中的每隻寶可夢
    for pokemon in my_team:
        if not pokemon:
            continue

        # 計算對對手的傷害倍率
        matchup = analyze_battle_matchup(pokemon, opponent_pokemon)
        effectiveness = matchup.get("effectiveness", 0)

        # 選擇倍率最高的
        if effectiveness > best_score:
            best_score = effectiveness
            best_pokemon = pokemon

    return best_pokemon or my_team[0] if my_team else "請提供您的隊伍"
```

算法流程

```
輸入: 對手寶可夢、我的隊伍
   ↓
初始化: best_score = 0, best_pokemon = None
   ↓
FOR each 寶可夢 IN 我的隊伍:
   ↓
   計算該寶可夢對對手的傷害倍率
   ↓
   IF 倍率 > best_score:
      更新 best_score 和 best_pokemon
   ↓
返回 best_pokemon
```

3. 對戰組合分析

```python
# 檔案: backend/main.py

def analyze_battle_matchup(my_pokemon: str, opponent_pokemon: str) -> dict:
    """分析對戰組合（使用 PokeAPI 數據）"""
    # 獲取雙方數據
    my_data = get_pokemon_data(my_pokemon)
    if not my_data:
        my_data = POKEMON_DATA_FALLBACK.get(my_pokemon, {})

    opp_data = get_pokemon_data(opponent_pokemon)
    if not opp_data:
        opp_data = POKEMON_DATA_FALLBACK.get(opponent_pokemon, {})

    # 提取屬性
    my_types = my_data.get("type", [])
    opp_types = opp_data.get("type", [])

    # 計算相剋倍率
    effectiveness = calculate_type_effectiveness(my_types, opp_types)
    opp_effectiveness = calculate_type_effectiveness(opp_types, my_types)

    # 判斷優勢
    recommendation = "中性"
    if effectiveness >= 2:
        recommendation = "優勢"
    elif effectiveness <= 0.5:
        recommendation = "劣勢"

    # 構建
    result = {
        "my_pokemon": my_pokemon,
        "opponent_pokemon": opponent_pokemon,
        "effectiveness": round(effectiveness, 2),
        "opponent_effectiveness": round(opp_effectiveness, 2),
        "recommendation": recommendation,
        "my_types": my_types,
        "opponent_types": opp_types,
    }

    # 額外資訊
    if "stats" in my_data:
        result["my_stats"] = my_data["stats"]
    if "stats" in opp_data:
        result["opponent_stats"] = opp_data["stats"]
    if "sprite" in my_data:
        result["my_sprite"] = my_data["sprite"]
    if "sprite" in opp_data:
        result["opponent_sprite"] = opp_data["sprite"]

    return result
```

4. 數據緩存

```python
# 檔案: backend/main.py

# 全局緩存
POKEMON_DATA_CACHE = {}

def get_pokemon_data(pokemon_name: str) -> Optional[dict]:
    """獲取寶可夢數據（優先從緩存，其次從 PokeAPI）"""
    # 檢查緩存
    if pokemon_name in POKEMON_DATA_CACHE:
        return POKEMON_DATA_CACHE[pokemon_name]

    # 從 PokeAPI 獲取
    try:
        pokemon_data = get_pokemon_by_name(pokemon_name)
        if pokemon_data:
            # 格式化數據
            cached_data = {
                "type": pokemon_data.get("types", []),
                "name": pokemon_data.get("name", pokemon_name),
                "english_name": pokemon_data.get("english_name", ""),
                "stats": pokemon_data.get("stats", {}),
                "moves": pokemon_data.get("moves", []),
                "sprite": pokemon_data.get("sprite", ""),
                "height": pokemon_data.get("height", 0),
                "weight": pokemon_data.get("weight", 0),
            }
            # 存入緩存
            POKEMON_DATA_CACHE[pokemon_name] = cached_data
            return cached_data
    except Exception as e:
        print(f"獲取 {pokemon_name} 數據失敗: {e}")

    return None
```

緩存

- 記憶體緩存：使用 Python 儲存
- 緩存鍵：寶可夢中文名稱
- 緩存時機：首次獲取數據後
- 緩存內容：格式化後的數據結構

5. 名稱映射

```python
# 檔案: backend/pokeapi_service.py

# 英文 → 中文
POKEMON_NAME_MAP = {
    "pikachu": "皮卡丘",
    "charizard": "噴火龍",
    "blastoise": "水箭龜",
    # ... 更多映射
}

# 中文 → 英文（反向映射）
POKEMON_NAME_MAP_REVERSE = {v: k for k, v in POKEMON_NAME_MAP.items()}
```

名稱轉換流程

```python
# 檔案: backend/pokeapi_service.py

def get_pokemon_by_name(name: str) -> Optional[Dict]:
    """根據名稱獲取寶可夢數據（支持中文和英文）"""
    # 如果是中文，轉換為英文名稱
    if name in POKEMON_NAME_MAP_REVERSE:
        english_name = POKEMON_NAME_MAP_REVERSE[name]
        original_name = name  # 保留原始中文名稱
    else:
        english_name = name.lower().replace(" ", "-")
        original_name = POKEMON_NAME_MAP.get(english_name, name)

    # 調PokeAPI（使用英文名稱）
    response = requests.get(f"{POKEAPI_BASE}/pokemon/{english_name}", timeout=10)

    # 解析數據並返回
    return parse_pokemon_data(data, original_name)
```

前端細節

主應用狀態

```javascript
// 檔案: src/App.jsx

function App() {
  // 定義
  const [messages, setMessages] = useState([...])
  const [battleContext, setBattleContext] = useState({
    my_team: [],
    opponent_pokemon: '',
  })

  // 更新函數
  const updateBattleContext = (newContext) => {
    setBattleContext(newContext)
  }

  // 子組件通過回調更新副組件
  return (
    <BattleContext
      context={battleContext}
      onUpdate={updateBattleContext}
    />
  )
}
```

子組件狀態更新

```javascript
// 檔案: src/components/BattleContext.jsx

function BattleContext({ context, onUpdate }) {
  const handleAddToTeam = () => {
    // 通過回調函數更新副組件
    onUpdate({
      ...context,
      my_team: [...context.my_team, newPokemon],
    });
  };
}
```

即時分析觸發機制

```javascript
// 檔案: src/components/BattleContext.jsx

const analyzeQuickMatchup = async () => {
  const opponentName =
    typeof context.opponent_pokemon === "object"
      ? context.opponent_pokemon?.name
      : context.opponent_pokemon;
  const teamNames = context.my_team
    .map((p) => (typeof p === "string" ? p : p.name))
    .filter(Boolean);

  if (opponentName && teamNames.length > 0) {
    try {
      const response = await axios.post(`${API_BASE}/api/recommend`, null, {
        params: {
          opponent_pokemon: opponentName,
          my_team: teamNames,
        },
      });
      setQuickAnalysis(response.data);
    } catch (error) {
      console.error("分析失敗:", error);
    }
  }
};

// 監聽變化，自動觸發分析
React.useEffect(() => {
  analyzeQuickMatchup();
}, [context.opponent_pokemon, context.my_team]);
```

後端 API 實現

```python
# 檔案: backend/main.py

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """AI聊天機器人（使用 ZHIPU AI GLM）"""
    if not client:
        raise HTTPException(
            status_code=503,
            detail="AI 聊天功能不可用：請在 .env 文件中設置 ZHIPU_API_KEY"
        )

    try:
        # 獲取可用寶可夢列表
        pokemon_list_data = get_pokemon_list(limit=151)
        available_pokemon = (
            [p["name"] for p in pokemon_list_data]
            if pokemon_list_data
            else list(POKEMON_DATA_FALLBACK.keys())
        )

        # 構建系統提示詞
        system_prompt = f"""你是一個專業的寶可夢對戰顧問..."""

        # 構建消息列表
        messages = [{"role": "system", "content": system_prompt}]

        # 添加對戰上下文
        if request.battle_context:
            context_msg = f"\n對戰上下文：{json.dumps(request.battle_context, ensure_ascii=False)}"
            messages.append({"role": "system", "content": context_msg})

        # 添加對話歷史
        for msg in request.messages:
            messages.append({"role": msg.role, "content": msg.content})

        # 調用 ZHIPU AI
        response = client.chat.completions.create(
            model="glm-3-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )

        ai_message = response.choices[0].message.content

        # 生成推薦（如有對戰上下文）
        recommendations = None
        if request.battle_context:
            battle_ctx = request.battle_context
            if "my_team" in battle_ctx and "opponent_pokemon" in battle_ctx:
                opponent = battle_ctx["opponent_pokemon"]
                if isinstance(opponent, dict) and "name" in opponent:
                    opponent = opponent["name"]

                my_team = battle_ctx["my_team"]
                if isinstance(my_team, list) and my_team:
                    team_names = [p if isinstance(p, str) else p.get("name") for p in my_team]
                    recommended = recommend_best_pokemon(opponent, team_names)
                    matchup = analyze_battle_matchup(recommended, opponent)

                    recommendations = {
                        "recommended_pokemon": recommended,
                        "matchup": matchup
                    }

        return ChatResponse(
            message=ai_message,
            recommendations=recommendations
        )

    except HTTPException:
        raise
    except Exception as e:
        print(f"AI 聊天處理錯誤: {e}")
        raise HTTPException(status_code=500, detail=f"AI 聊天處理失敗: {str(e)}")
```

PokeAPI 數據

```python
# 檔案: backend/pokeapi_service.py

def parse_pokemon_data(data: Dict, original_name: str) -> Dict:
    """解析 PokeAPI 返回的數據"""
    # 獲取中文名稱
    chinese_name = original_name
    for name_entry in data.get("names", []):
        if name_entry.get("language", {}).get("name") == "zh-Hant":
            chinese_name = name_entry.get("name", original_name)
            break

    # 獲取類型（轉換為中文）
    types = []
    for type_entry in data.get("types", []):
        type_name = type_entry["type"]["name"]
        chinese_type = TYPE_NAME_MAP.get(type_name, type_name)
        types.append(chinese_type)

    # 獲取能力值
    stats = {}
    for stat_entry in data.get("stats", []):
        stat_name = stat_entry["stat"]["name"]
        stat_value = stat_entry["base_stat"]
        stats[stat_name] = stat_value

    # 獲取招式（前10個）
    moves = []
    for move_entry in data.get("moves", [])[:10]:
        move_name = move_entry["move"]["name"]
        moves.append(move_name)

    return {
        "id": data.get("id"),
        "name": chinese_name,
        "english_name": data.get("name"),
        "types": types,
        "stats": stats,
        "moves": moves,
        "height": data.get("height") / 10,  # 轉換為米
        "weight": data.get("weight") / 10,  # 轉換為公斤
        "sprite": data.get("sprites", {}).get("front_default", ""),
    }
```

```

```
