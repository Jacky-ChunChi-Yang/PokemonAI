import React, { useState, useEffect } from 'react'
import './PokemonStatsEditor.css'
import axios from 'axios'

const API_BASE = 'http://localhost:3001'

function PokemonStatsEditor({ pokemonName, initialData = {}, onSave, onCancel, isOpponent = false }) {
  const [stats, setStats] = useState({
    hp: initialData.stats?.hp || '',
    attack: initialData.stats?.attack || '',
    defense: initialData.stats?.defense || '',
    'special-attack': initialData.stats?.['special-attack'] || '',
    'special-defense': initialData.stats?.['special-defense'] || '',
    speed: initialData.stats?.speed || '',
  })
  const [level, setLevel] = useState(initialData.level || 50)
  const [baseStats, setBaseStats] = useState(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (pokemonName && !initialData.stats) {
      setLoading(true)
      axios.get(`${API_BASE}/api/pokemon/${pokemonName}`)
        .then(res => {
          if (res.data.stats) {
            setBaseStats(res.data.stats)
            if (!initialData.stats) {
              setStats(res.data.stats)
            }
          }
        })
        .catch(err => {
          console.error('Failed to fetch Pokémon data:', err)
        })
        .finally(() => {
          setLoading(false)
        })
    }
  }, [pokemonName, initialData.stats])

  const handleStatChange = (statName, value) => {
    setStats(prev => ({
      ...prev,
      [statName]: value === '' ? '' : parseInt(value) || 0
    }))
  }

  const handleSave = () => {
    const cleanedStats = {}
    Object.entries(stats).forEach(([key, value]) => {
      if (value !== '' && value !== null && value !== undefined) {
        cleanedStats[key] = value
      }
    })
    
    onSave({
      name: pokemonName,
      level: level || undefined,
      stats: Object.keys(cleanedStats).length > 0 ? cleanedStats : undefined
    })
  }

  const handleUseBaseStats = () => {
    if (baseStats) {
      setStats(baseStats)
    }
  }

  return (
    <div className="pokemon-stats-editor">
      <div className="stats-editor-header">
        <h4>{isOpponent ? 'Opponent' : 'My'} - {pokemonName}</h4>
        {baseStats && (
          <button 
            className="use-base-stats-btn"
            onClick={handleUseBaseStats}
            title="Use Base Stats"
          >
            Use Base Stats
          </button>
        )}
      </div>
      
      <div className="stats-editor-content">
        <div className="stat-group">
          <label>Level</label>
          <input
            type="number"
            min="1"
            max="100"
            value={level}
            onChange={(e) => setLevel(parseInt(e.target.value) || 50)}
            placeholder="50"
          />
        </div>

        <div className="stats-grid">
          <div className="stat-item">
            <label>HP</label>
            <input
              type="number"
              min="0"
              value={stats.hp}
              onChange={(e) => handleStatChange('hp', e.target.value)}
              placeholder={baseStats?.hp || '0'}
            />
          </div>

          <div className="stat-item">
            <label>Attack</label>
            <input
              type="number"
              min="0"
              value={stats.attack}
              onChange={(e) => handleStatChange('attack', e.target.value)}
              placeholder={baseStats?.attack || '0'}
            />
          </div>

          <div className="stat-item">
            <label>Defense</label>
            <input
              type="number"
              min="0"
              value={stats.defense}
              onChange={(e) => handleStatChange('defense', e.target.value)}
              placeholder={baseStats?.defense || '0'}
            />
          </div>

          <div className="stat-item">
            <label>Sp. Attack</label>
            <input
              type="number"
              min="0"
              value={stats['special-attack']}
              onChange={(e) => handleStatChange('special-attack', e.target.value)}
              placeholder={baseStats?.['special-attack'] || '0'}
            />
          </div>

          <div className="stat-item">
            <label>Sp. Defense</label>
            <input
              type="number"
              min="0"
              value={stats['special-defense']}
              onChange={(e) => handleStatChange('special-defense', e.target.value)}
              placeholder={baseStats?.['special-defense'] || '0'}
            />
          </div>

          <div className="stat-item">
            <label>Speed</label>
            <input
              type="number"
              min="0"
              value={stats.speed}
              onChange={(e) => handleStatChange('speed', e.target.value)}
              placeholder={baseStats?.speed || '0'}
            />
          </div>
        </div>

        {loading && (
          <div className="loading-indicator">Loading...</div>
        )}

        <div className="stats-editor-actions">
          <button className="save-btn" onClick={handleSave}>
            Save
          </button>
          <button className="cancel-btn" onClick={onCancel}>
            Cancel
          </button>
        </div>
      </div>
    </div>
  )
}

export default PokemonStatsEditor

