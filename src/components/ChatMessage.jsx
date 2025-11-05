import React from 'react'
import './ChatMessage.css'

function ChatMessage({ message, pokemonList }) {
  const isUser = message.role === 'user'
  const recommendations = message.recommendations

  return (
    <div className={`message ${message.role}`}>
      <div className="message-content">
        <div className="message-text">{message.content}</div>
        
        {recommendations && recommendations.recommended_pokemon && (
          <div className="recommendation-box">
            <h4>Recommended Pokémon</h4>
            <div className="recommended-pokemon">
              {recommendations.matchup && recommendations.matchup.my_sprite && (
                <img 
                  src={recommendations.matchup.my_sprite} 
                  alt={recommendations.recommended_pokemon}
                  className="pokemon-sprite"
                />
              )}
              <span>{recommendations.recommended_pokemon}</span>
            </div>
            {recommendations.matchup && (
              <div className="matchup-info">
                <div className="matchup-stat">
                  <span>Damage Multiplier:</span>
                  <span className={`effectiveness ${getEffectivenessClass(recommendations.matchup.effectiveness)}`}>
                    {recommendations.matchup.effectiveness}x
                  </span>
                </div>
                <div className="matchup-stat">
                  <span>Battle Advantage:</span>
                  <span className={`status ${recommendations.matchup.recommendation}`}>
                    {recommendations.matchup.recommendation}
                  </span>
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

function getEffectivenessClass(effectiveness) {
  if (effectiveness >= 2) return 'super-effective'
  if (effectiveness <= 0.5) return 'not-effective'
  return 'neutral'
}

export default ChatMessage

