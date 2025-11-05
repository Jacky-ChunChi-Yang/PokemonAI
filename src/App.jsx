import React, { useState, useRef, useEffect } from 'react'
import ChatMessage from './components/ChatMessage'
import BattleContext from './components/BattleContext'
import './App.css'
import axios from 'axios'

const API_BASE = 'http://localhost:3001'

function App() {
  const [messages, setMessages] = useState([
    {
      role: 'assistant',
      content: 'Hello! I can help you analyze battle matchups, recommend the best Pokémon, and provide battle strategy advice.'
    }
  ])
  const [input, setInput] = useState('')
  const [isLoading, setIsLoading] = useState(false)
  const [battleContext, setBattleContext] = useState({
    my_team: [], 
    opponent_pokemon: '', 
    opponent_stats: null
  })
  const [pokemonList, setPokemonList] = useState([])
  const messagesEndRef = useRef(null)

  useEffect(() => {
    axios.get(`${API_BASE}/api/pokemon`)
      .then(res => {
        if (res.data && res.data.pokemon && Array.isArray(res.data.pokemon)) {
          setPokemonList(res.data.pokemon)
        } else {
          console.error('Failed to fetch Pokémon list', res.data)
          setPokemonList([])
        }
      })
      .catch(err => {
        console.error('Failed to fetch Pokémon list:', err)
        setPokemonList([])
      })
  }, [])

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages])

  const handleSend = async () => {
    if (!input.trim() || isLoading) return

    const userMessage = input.trim()
    setInput('')
    setMessages(prev => [...prev, { role: 'user', content: userMessage }])
    setIsLoading(true)

    try {
      const response = await axios.post(`${API_BASE}/api/chat`, {
        messages: [
          ...messages.map(m => ({ role: m.role, content: m.content })),
          { role: 'user', content: userMessage }
        ],
        battle_context: (battleContext.my_team.length > 0 || (typeof battleContext.opponent_pokemon === 'object' ? battleContext.opponent_pokemon.name : battleContext.opponent_pokemon)) ? battleContext : null
      })

      const assistantMessage = {
        role: 'assistant',
        content: response.data.message,
        recommendations: response.data.recommendations
      }

      setMessages(prev => [...prev, assistantMessage])
    } catch (error) {
      console.error('Failed to send message:', error)
      setMessages(prev => [...prev, {
        role: 'assistant',
        content: 'An error occurred. Please make sure the backend server is running'
      }])
    } finally {
      setIsLoading(false)
    }
  }

  const handleKeyPress = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const updateBattleContext = (newContext) => {
    setBattleContext(newContext)
  }

  const handleAddBattleContextToInput = () => {
    let message = ''
    
    const formatTeamInfo = (team) => {
      return team.map(p => {
        if (typeof p === 'string') {
          return p
        }
        let info = p.name
        if (p.level) info += ` (Lv.${p.level})`
        if (p.stats) {
          const statsStr = Object.entries(p.stats)
            .filter(([_, val]) => val !== undefined && val !== null && val !== '')
            .map(([key, val]) => `${key}: ${val}`)
            .join(', ')
          if (statsStr) info += ` [${statsStr}]`
        }
        return info
      }).join(', ')
    }
    
    const teamStr = formatTeamInfo(battleContext.my_team)
    const opponentName = typeof battleContext.opponent_pokemon === 'object' 
      ? battleContext.opponent_pokemon.name 
      : battleContext.opponent_pokemon
    
    let opponentInfo = opponentName
    if (typeof battleContext.opponent_pokemon === 'object') {
      if (battleContext.opponent_pokemon.level) {
        opponentInfo += ` (Lv.${battleContext.opponent_pokemon.level})`
      }
      if (battleContext.opponent_pokemon.stats) {
        const statsStr = Object.entries(battleContext.opponent_pokemon.stats)
          .filter(([_, val]) => val !== undefined && val !== null && val !== '')
          .map(([key, val]) => `${key}: ${val}`)
          .join(', ')
        if (statsStr) opponentInfo += ` [${statsStr}]`
      }
    }
    
    if (battleContext.my_team.length > 0 && opponentName) {
      message = `My team has: ${teamStr}. The opponent sent out ${opponentInfo}. Please analyze the battle matchup and recommend the best Pokémon to send out and battle strategy.`
    } else if (battleContext.my_team.length > 0) {
      message = `My team has: ${teamStr}. Please analyze the strengths and weaknesses of this team.`
    } else if (opponentName) {
      message = `The opponent sent out ${opponentInfo}. Please recommend which Pokémon I should send out to counter it.`
    } else {
      return
    }
    
    setInput(message)
    setTimeout(() => {
      const inputElement = document.querySelector('.input-container input')
      if (inputElement) {
        inputElement.focus()
        inputElement.setSelectionRange(message.length, message.length)
      }
    }, 100)
  }

  return (
    <div className="app">
      <div className="app-header">
        <h1>Pokémon Battle Recommendation System</h1>
      </div>
      
      <div className="app-container">
        <div className="chat-container">
          <div className="messages-container">
            {messages.map((msg, idx) => (
              <ChatMessage
                key={idx}
                message={msg}
                pokemonList={pokemonList}
              />
            ))}
            {isLoading && (
              <div className="message assistant">
                <div className="typing-indicator">
                  <span></span>
                  <span></span>
                  <span></span>
                </div>
              </div>
            )}
            <div ref={messagesEndRef} />
          </div>
          
          <div className="input-container">
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              onKeyPress={handleKeyPress}
              placeholder="Enter your question... "
              disabled={isLoading}
            />
            <button onClick={handleSend} disabled={isLoading || !input.trim()}>
              Send
            </button>
          </div>
        </div>

        <div className="sidebar">
          <BattleContext
            context={battleContext}
            onUpdate={updateBattleContext}
            pokemonList={pokemonList}
            onAddToInput={handleAddBattleContextToInput}
          />
        </div>
      </div>
    </div>
  )
}

export default App

