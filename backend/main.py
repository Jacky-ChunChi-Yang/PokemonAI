from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import json
try:
    from zhipuai import ZhipuAI
    ZHIPU_AI_AVAILABLE = True
except ImportError:
    ZHIPU_AI_AVAILABLE = False
    print("zhipuai not installed, please run: pip install zhipuai")
from pokeapi_service import (
    get_pokemon_by_name,
    get_pokemon_list,
    calculate_type_effectiveness,
    POKEMON_NAME_MAP,
    POKEMON_NAME_MAP_REVERSE,
)

load_dotenv()

app = FastAPI(title="Pokémon Battle Recommendation System")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


zhipu_api_key = os.getenv("ZHIPU_API_KEY")
client = None

if ZHIPU_AI_AVAILABLE and zhipu_api_key:
    try:
        client = ZhipuAI(api_key=zhipu_api_key)
        print("Using ZHIPU AI GLM as AI service")
    except Exception as e:
        print(f"ZHIPU AI initialization failed: {e}")
        print(" Please check if ZHIPU_API_KEY is correctly set")
else:
    if not ZHIPU_AI_AVAILABLE:
        print("zhipuai package not installed")
        print(" Please run: pip install zhipuai")
    if not zhipu_api_key:
        print("ZHIPU_API_KEY not set, AI chat feature will be unavailable")
        print(" Please set ZHIPU_API_KEY in .env file")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatRequest(BaseModel):
    messages: List[ChatMessage]
    battle_context: Optional[dict] = None

class ChatResponse(BaseModel):
    message: str
    recommendations: Optional[dict] = None

POKEMON_DATA_CACHE = {}

def get_pokemon_data(pokemon_name: str) -> Optional[dict]:
    """Get Pokémon data (prefer cache, then from PokeAPI)"""

    if pokemon_name in POKEMON_DATA_CACHE:
        return POKEMON_DATA_CACHE[pokemon_name]
    
    # Fetch from PokeAPI
    try:
        pokemon_data = get_pokemon_by_name(pokemon_name)
        if pokemon_data:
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
            POKEMON_DATA_CACHE[pokemon_name] = cached_data
            return cached_data
    except Exception as e:
        print(f"Failed to fetch {pokemon_name} data: {e}")
    
    return None

POKEMON_DATA_FALLBACK = {
    "pikachu": {"type": ["electric"]},
    "charizard": {"type": ["fire", "flying"]},
    "blastoise": {"type": ["water"]},
    "bulbasaur": {"type": ["grass", "poison"]},
    "snorlax": {"type": ["normal"]},
    "dragonite": {"type": ["dragon", "flying"]},
    "gengar": {"type": ["ghost", "poison"]},
    "gyarados": {"type": ["water", "flying"]},
    "tyranitar": {"type": ["rock", "dark"]},
    "lucario": {"type": ["fighting", "steel"]},
}


def analyze_battle_matchup(my_pokemon: str, opponent_pokemon: str) -> dict:
    """Analyze battle matchup (using PokeAPI data)"""
    my_data = get_pokemon_data(my_pokemon)
    if not my_data:
        my_data = POKEMON_DATA_FALLBACK.get(my_pokemon, {})
    
    opp_data = get_pokemon_data(opponent_pokemon)
    if not opp_data:
        opp_data = POKEMON_DATA_FALLBACK.get(opponent_pokemon, {})
    
    if not my_data or not opp_data:
        return {"error": "Pokémon data not found", "my_pokemon": my_pokemon, "opponent_pokemon": opponent_pokemon}
    
    my_types = my_data.get("type", [])
    opp_types = opp_data.get("type", [])
    
    if not my_types or not opp_types:
        return {"error": "Unable to fetch Pokémon type data"}
    
    effectiveness = calculate_type_effectiveness(my_types, opp_types)
    opp_effectiveness = calculate_type_effectiveness(opp_types, my_types)
    
    recommendation = "neutral"
    if effectiveness >= 2:
        recommendation = "advantage"
    elif effectiveness <= 0.5:
        recommendation = "disadvantage"
    
    result = {
        "my_pokemon": my_pokemon,
        "opponent_pokemon": opponent_pokemon,
        "effectiveness": round(effectiveness, 2),
        "opponent_effectiveness": round(opp_effectiveness, 2),
        "recommendation": recommendation,
        "my_types": my_types,
        "opponent_types": opp_types,
    }
    
    if "stats" in my_data:
        result["my_stats"] = my_data["stats"]
    if "stats" in opp_data:
        result["opponent_stats"] = opp_data["stats"]
    if "sprite" in my_data:
        result["my_sprite"] = my_data["sprite"]
    if "sprite" in opp_data:
        result["opponent_sprite"] = opp_data["sprite"]
    
    return result

def recommend_best_pokemon(opponent_pokemon: str, my_team: List[str]) -> str:
    """Recommend the best Pokémon"""
    if not my_team or not isinstance(my_team, list):
        return "Please provide your team"
    
    best_pokemon = None
    best_score = 0
    
    for pokemon in my_team:
        if not pokemon:
            continue

        pokemon_name = pokemon
        if isinstance(pokemon, dict):
            pokemon_name = pokemon.get("name", "")
        elif not isinstance(pokemon, str):
            continue
        
        if not pokemon_name:
            continue
            
        matchup = analyze_battle_matchup(pokemon_name, opponent_pokemon)
        effectiveness = matchup.get("effectiveness", 0)
        if effectiveness > best_score:
            best_score = effectiveness
            best_pokemon = pokemon_name
    
    if best_pokemon:
        return best_pokemon
    
    for pokemon in my_team:
        if isinstance(pokemon, dict):
            if "name" in pokemon:
                return pokemon["name"]
        elif isinstance(pokemon, str) and pokemon:
            return pokemon
    
    return "Please provide your team"

@app.get("/")
async def root():
    return {"message": "Pokémon Battle Recommendation System API"}

@app.get("/api/pokemon")
async def get_pokemon_list_endpoint(limit: int = 151, offset: int = 0):
    """Get all available Pokémon list (from PokeAPI)"""
    try:
        pokemon_list = get_pokemon_list(limit=limit, offset=offset)
        if pokemon_list:
            return {
                "pokemon": [p["name"] for p in pokemon_list],
                "pokemon_details": pokemon_list,
                "total": len(pokemon_list),
            }
    except Exception as e:
        print(f"Failed to fetch Pokémon list: {e}")
    
    cached_names = list(POKEMON_DATA_CACHE.keys())
    fallback_names = list(POKEMON_DATA_FALLBACK.keys())
    all_names = list(set(cached_names + fallback_names))
    
    return {
        "pokemon": all_names,
        "pokemon_details": [{"name": name} for name in all_names],
        "total": len(all_names),
        "note": "Using fallback data, some features may be limited",
    }

@app.get("/api/pokemon/{pokemon_name}")
async def get_pokemon_detail(pokemon_name: str):
    """Get detailed information for a single Pokémon"""
    try:
        pokemon_data = get_pokemon_data(pokemon_name)
        if pokemon_data:
            return pokemon_data
        detailed_data = get_pokemon_by_name(pokemon_name)
        if detailed_data:
            return detailed_data
        
        raise HTTPException(status_code=404, detail=f"Pokémon not found: {pokemon_name}")
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to fetch Pokémon data: {str(e)}")

@app.post("/api/analyze")
async def analyze_matchup(my_pokemon: str, opponent_pokemon: str):
    """Analyze battle matchup"""
    result = analyze_battle_matchup(my_pokemon, opponent_pokemon)
    return result

@app.post("/api/recommend")
async def recommend_pokemon(opponent_pokemon: str, my_team: List[str]):
    """Recommend the best Pokémon"""
    best = recommend_best_pokemon(opponent_pokemon, my_team)
    matchup = analyze_battle_matchup(best, opponent_pokemon)
    return {
        "recommended_pokemon": best,
        "matchup_analysis": matchup
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """AI chatbot (using ZHIPU AI GLM)"""
    if not client:
        raise HTTPException(
            status_code=503,
            detail="AI chat feature unavailable: Please set ZHIPU_API_KEY in .env file"
        )
    
    try:
        # Get available Pokémon list
        try:
            pokemon_list_data = get_pokemon_list(limit=151)
            available_pokemon = (
                [p["name"] for p in pokemon_list_data] 
                if pokemon_list_data 
                else list(POKEMON_DATA_FALLBACK.keys())
            )
        except Exception as e:
            print(f"Failed to fetch Pokémon list, using fallback list: {e}")
            available_pokemon = list(POKEMON_DATA_FALLBACK.keys())
        
        # Build system prompt
        system_prompt = f"""You are a professional Pokémon battle advisor. Your task is to help players make the best decisions in battles.

Available Pokémon (partial list):
{", ".join(available_pokemon[:50])}

Type effectiveness knowledge:
- Fire > Grass, Bug, Steel, Ice
- Water > Fire, Ground, Rock
- Electric > Water, Flying (not effective against Ground)
- Grass > Water, Ground, Rock
- Fighting > Normal, Ice, Rock, Dark, Steel
- Psychic > Fighting, Poison
- Ground > Fire, Electric, Poison, Rock, Steel (not effective against Flying)
- Flying > Grass, Fighting, Bug
- etc...

Please provide professional battle advice based on the player's questions, including:
1. Recommended Pokémon to send out
2. Type effectiveness analysis
3. Battle strategy suggestions
4. Weaknesses to watch out for

Keep your answers concise, practical, and in English."""

        messages = [{"role": "system", "content": system_prompt}]

        if request.battle_context:
            context_msg = f"\nBattle context: {json.dumps(request.battle_context, ensure_ascii=False)}"
            messages.append({"role": "system", "content": context_msg})

        for msg in request.messages:
            messages.append({"role": msg.role, "content": msg.content})
        
        response = client.chat.completions.create(
            model="glm-3-turbo",
            messages=messages,
            temperature=0.7,
            max_tokens=500
        )
        
        ai_message = response.choices[0].message.content
        
        recommendations = None
        if request.battle_context:
            battle_ctx = request.battle_context
            # Process opponent_pokemon (if exists)
            opponent = None
            if "opponent_pokemon" in battle_ctx:
                opponent = battle_ctx["opponent_pokemon"]
                if isinstance(opponent, dict) and "name" in opponent:
                    opponent = opponent["name"]
                elif not isinstance(opponent, str):
                    opponent = None
            
            # Process my_team: convert dict objects to string list
            my_team = []
            if "my_team" in battle_ctx:
                my_team_raw = battle_ctx["my_team"]
                if isinstance(my_team_raw, list) and my_team_raw:
                    for pokemon in my_team_raw:
                        if isinstance(pokemon, dict):
                            # If it's a dict, extract name field
                            if "name" in pokemon:
                                my_team.append(pokemon["name"])
                        elif isinstance(pokemon, str):
                            # If it's a string, use directly
                            my_team.append(pokemon)
            
            # If team and opponent exist, generate recommendations
            if my_team and opponent:
                try:
                    recommended = recommend_best_pokemon(str(opponent), my_team)
                    if recommended and isinstance(recommended, str):
                        matchup = analyze_battle_matchup(recommended, str(opponent))
                        recommendations = {
                            "recommended_pokemon": recommended,
                            "matchup": matchup
                        }
                except Exception as e:
                    print(f"Error generating recommendations: {e}")
                    import traceback
                    traceback.print_exc()
                    # Don't affect main response, just don't return recommendations
        
        return ChatResponse(
            message=ai_message,
            recommendations=recommendations
        )
    
    except HTTPException:
        raise
    except Exception as e:
        print(f"AI chat processing error: {e}")
        raise HTTPException(status_code=500, detail=f"AI chat processing failed: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 3001))
    uvicorn.run(app, host="0.0.0.0", port=port)

