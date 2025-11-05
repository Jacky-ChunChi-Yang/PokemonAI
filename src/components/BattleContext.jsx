import React, { useState } from 'react'
import './BattleContext.css'
import axios from 'axios'
import PokemonStatsEditor from './PokemonStatsEditor'

const API_BASE = 'http://localhost:3001'

function BattleContext({ context, onUpdate, pokemonList, onAddToInput }) {
  const [selectedTeamPokemon, setSelectedTeamPokemon] = useState('')
  const [selectedOpponentPokemon, setSelectedOpponentPokemon] = useState('')
  const [quickAnalysis, setQuickAnalysis] = useState(null)
  const [editingPokemon, setEditingPokemon] = useState(null) // { type: 'team' | 'opponent', index?: number, name: string }

  const handleAddToTeam = () => {
    if (selectedTeamPokemon) {
      const pokemonName = selectedTeamPokemon
      const exists = context.my_team.some(p => 
        (typeof p === 'string' ? p === pokemonName : p.name === pokemonName)
      )
      
      if (!exists) {
        const newPokemon = { name: pokemonName }
        onUpdate({
          ...context,
          my_team: [...context.my_team, newPokemon]
        })
        setSelectedTeamPokemon('')
        setEditingPokemon({ type: 'team', index: context.my_team.length, name: pokemonName })
      }
    }
  }

  const handleRemoveFromTeam = (pokemon) => {
    const pokemonName = typeof pokemon === 'string' ? pokemon : pokemon.name
    onUpdate({
      ...context,
      my_team: context.my_team.filter(p => 
        (typeof p === 'string' ? p !== pokemonName : p.name !== pokemonName)
      )
    })
  }

  const handleEditPokemon = (pokemon, index) => {
    const pokemonName = typeof pokemon === 'string' ? pokemon : pokemon.name
    setEditingPokemon({ type: 'team', index, name: pokemonName })
  }

  const handleSetOpponent = () => {
    if (selectedOpponentPokemon) {
      const pokemonName = selectedOpponentPokemon
      onUpdate({
        ...context,
        opponent_pokemon: { name: pokemonName }
      })
      setSelectedOpponentPokemon('')
      setEditingPokemon({ type: 'opponent', name: pokemonName })
      analyzeQuickMatchup()
    }
  }

  const handleEditOpponent = () => {
    const opponentName = typeof context.opponent_pokemon === 'string' 
      ? context.opponent_pokemon 
      : context.opponent_pokemon.name
    setEditingPokemon({ type: 'opponent', name: opponentName })
  }

  const handleSavePokemonStats = (data) => {
    if (editingPokemon.type === 'team') {
      const newTeam = [...context.my_team]
      newTeam[editingPokemon.index] = data
      onUpdate({
        ...context,
        my_team: newTeam
      })
    } else {
      onUpdate({
        ...context,
        opponent_pokemon: data
      })
    }
    setEditingPokemon(null)
    analyzeQuickMatchup()
  }

  const analyzeQuickMatchup = async () => {
    const opponentName = typeof context.opponent_pokemon === 'object' 
      ? context.opponent_pokemon?.name 
      : context.opponent_pokemon
    const teamNames = context.my_team.map(p => typeof p === 'string' ? p : p.name).filter(Boolean)
    
    if (opponentName && teamNames.length > 0) {
      try {
        const response = await axios.post(`${API_BASE}/api/recommend`, null, {
          params: {
            opponent_pokemon: opponentName,
            my_team: teamNames
          }
        })
        setQuickAnalysis(response.data)
      } catch (error) {
        console.error('Analysis failed:', error)
      }
    }
  }

  React.useEffect(() => {
    analyzeQuickMatchup()
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [context.opponent_pokemon, context.my_team])

  if (process.env.NODE_ENV === 'development') {
    console.log('PokemonList length:', pokemonList.length)
  }

  return (
    <div className="battle-context">
      <h2>⚔️ Battle Settings</h2>
      
      {pokemonList.length === 0 && (
        <div style={{ 
          padding: '0.75rem', 
          background: '#fff3cd', 
          border: '1px solid #ffc107', 
          borderRadius: '6px', 
          marginBottom: '1rem',
          fontSize: '0.9rem',
          color: '#856404'
        }}>
          Loading Pokémon list... Please make sure the backend service is running
        </div>
      )}
      
      <div className="context-section">
        <h3>My Team</h3>
        <div className="pokemon-selector">
          <select
            value={selectedTeamPokemon}
            onChange={(e) => setSelectedTeamPokemon(e.target.value)}
            disabled={pokemonList.length === 0}
          >
            <option value="">
              {pokemonList.length === 0 ? 'Loading...' : 'Select Pokémon...'}
            </option>
            {pokemonList.map(pokemon => (
              <option key={pokemon} value={pokemon}>
                {pokemon}
              </option>
            ))}
          </select>
          <button onClick={handleAddToTeam} disabled={!selectedTeamPokemon || pokemonList.length === 0}>
            Add to Team
          </button>
        </div>
        
        <div className="team-list">
          {context.my_team.length === 0 ? (
            <p className="empty-state">Team is empty</p>
          ) : (
            context.my_team.map((pokemon, index) => {
              const pokemonName = typeof pokemon === 'string' ? pokemon : pokemon.name
              const isEditing = editingPokemon?.type === 'team' && editingPokemon?.index === index
              
              return (
                <div key={`${pokemonName}-${index}`}>
                  <div className="team-item">
                    <div className="team-item-info">
                      <span>{pokemonName}</span>
                      {typeof pokemon === 'object' && pokemon.level && (
                        <span className="pokemon-level">Lv.{pokemon.level}</span>
                      )}
                    </div>
                    <div className="team-item-actions">
                      <button 
                        className="edit-btn"
                        onClick={() => handleEditPokemon(pokemon, index)}
                        title="Edit Stats"
                      >
                        
                      </button>
                      <button onClick={() => handleRemoveFromTeam(pokemon)}>×</button>
                    </div>
                  </div>
                  {isEditing && (
                    <PokemonStatsEditor
                      pokemonName={pokemonName}
                      initialData={typeof pokemon === 'object' ? pokemon : {}}
                      onSave={handleSavePokemonStats}
                      onCancel={() => setEditingPokemon(null)}
                    />
                  )}
                </div>
              )
            })
          )}
        </div>
      </div>

      <div className="context-section">
        <h3>Opponent's Pokémon</h3>
        <div className="pokemon-selector">
          <select
            value={selectedOpponentPokemon}
            onChange={(e) => setSelectedOpponentPokemon(e.target.value)}
            disabled={pokemonList.length === 0}
          >
            <option value="">
              {pokemonList.length === 0 ? 'Loading...' : 'Select Opponent Pokémon...'}
            </option>
            {pokemonList.map(pokemon => (
              <option key={pokemon} value={pokemon}>
                {pokemon}
              </option>
            ))}
          </select>
          <button onClick={handleSetOpponent} disabled={!selectedOpponentPokemon || pokemonList.length === 0}>
            Set Opponent
          </button>
        </div>
        
        {context.opponent_pokemon && (
          <div>
            <div className="opponent-display">
              <div className="opponent-info">
                <span className="opponent-name">
                  {typeof context.opponent_pokemon === 'string' 
                    ? context.opponent_pokemon 
                    : context.opponent_pokemon.name}
                </span>
                {typeof context.opponent_pokemon === 'object' && context.opponent_pokemon.level && (
                  <span className="pokemon-level">Lv.{context.opponent_pokemon.level}</span>
                )}
              </div>
              <div className="opponent-actions">
                <button 
                  className="edit-btn"
                  onClick={handleEditOpponent}
                  title="Edit Stats"
                >
                  
                </button>
                <button onClick={() => onUpdate({ ...context, opponent_pokemon: '' })}>
                  Clear
                </button>
              </div>
            </div>
            {editingPokemon?.type === 'opponent' && (
              <PokemonStatsEditor
                pokemonName={typeof context.opponent_pokemon === 'string' 
                  ? context.opponent_pokemon 
                  : context.opponent_pokemon.name}
                initialData={typeof context.opponent_pokemon === 'object' ? context.opponent_pokemon : {}}
                onSave={handleSavePokemonStats}
                onCancel={() => setEditingPokemon(null)}
                isOpponent={true}
              />
            )}
          </div>
        )}
      </div>

      {quickAnalysis && (
        <div className="quick-analysis">
          <h3>🎯 Quick Analysis</h3>
          <div className="analysis-result">
            <div className="analysis-item recommended-pokemon-item">
              <span>Recommended:</span>
              <div className="recommended-pokemon-display">
                {quickAnalysis.matchup_analysis && quickAnalysis.matchup_analysis.my_sprite && (
                  <img 
                    src={quickAnalysis.matchup_analysis.my_sprite} 
                    alt={quickAnalysis.recommended_pokemon}
                    className="pokemon-sprite-small"
                  />
                )}
                <strong>{quickAnalysis.recommended_pokemon}</strong>
              </div>
            </div>
            {quickAnalysis.matchup_analysis && (
              <>
                <div className="analysis-item">
                  <span>Damage Multiplier:</span>
                  <span className={`effectiveness ${getEffectivenessClass(quickAnalysis.matchup_analysis.effectiveness)}`}>
                    {quickAnalysis.matchup_analysis.effectiveness}x
                  </span>
                </div>
                <div className="analysis-item">
                  <span>Battle Advantage:</span>
                  <span className={`status ${quickAnalysis.matchup_analysis.recommendation}`}>
                    {quickAnalysis.matchup_analysis.recommendation}
                  </span>
                </div>
              </>
            )}
          </div>
        </div>
      )}

      {(context.my_team.length > 0 || (typeof context.opponent_pokemon === 'object' ? context.opponent_pokemon?.name : context.opponent_pokemon)) && onAddToInput && (
        <div className="send-to-ai-section">
          <button 
            className="send-to-ai-button"
            onClick={onAddToInput}
            disabled={!context.my_team.length && !(typeof context.opponent_pokemon === 'object' ? context.opponent_pokemon.name : context.opponent_pokemon)}
          >
            Add Battle Context to Chat
          </button>
          <p className="send-to-ai-hint">
            {context.my_team.length > 0 && context.opponent_pokemon 
              ? `Will add: My team (${context.my_team.map(p => typeof p === 'string' ? p : p.name).join(', ')}) vs ${typeof context.opponent_pokemon === 'string' ? context.opponent_pokemon : context.opponent_pokemon.name}`
              : context.my_team.length > 0
              ? `Will add: My team (${context.my_team.map(p => typeof p === 'string' ? p : p.name).join(', ')})`
              : `Will add: Opponent ${typeof context.opponent_pokemon === 'string' ? context.opponent_pokemon : context.opponent_pokemon.name}`
            }
            <br />
            <span style={{ fontSize: '0.8rem', opacity: 0.8 }}>You can edit in the chat input before sending</span>
          </p>
        </div>
      )}
    </div>
  )
}

function getEffectivenessClass(effectiveness) {
  if (effectiveness >= 2) return 'super-effective'
  if (effectiveness <= 0.5) return 'not-effective'
  return 'neutral'
}

export default BattleContext

