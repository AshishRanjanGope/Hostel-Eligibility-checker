import React from 'react';

export function LightBackground() {
  return (
    <>
      {/* Base Gradients */}
      <div className="absolute inset-0" style={{
        background: 'linear-gradient(to top right, rgba(252, 231, 243, 0.6), rgba(243, 232, 255, 0.4), rgba(255, 237, 213, 0.6))'
      }}></div>
      <div className="absolute inset-0" style={{
        background: 'linear-gradient(to bottom left, rgba(255, 228, 230, 0.5), rgba(250, 245, 255, 0.3), rgba(253, 242, 248, 0.7))'
      }}></div>

      {/* NO DOTTED GRID - removed as requested */}

      {/* Ambient glowing floating blobs replacing tailwind arbitary classes */}
      {/* Ambient glowing blobs */}
      <div className="absolute rounded-full blur-3xl animate-pulse" style={{
        top: '10vh', left: '-10vw', width: '500px', height: '500px',
        background: 'linear-gradient(to bottom right, rgba(251, 207, 232, 0.6), rgba(254, 205, 211, 0.4))'
      }}></div>
      
      <div className="absolute rounded-full blur-3xl animate-pulse" style={{
        top: '20vh', right: '-5vw', width: '450px', height: '450px',
        background: 'linear-gradient(to bottom right, rgba(233, 213, 255, 0.6), rgba(249, 168, 212, 0.5))',
        animationDelay: '1s'
      }}></div>

      <div className="absolute rounded-full blur-3xl animate-pulse" style={{
        top: '80vh', left: '15vw', width: '400px', height: '400px',
        background: 'linear-gradient(to bottom right, rgba(254, 205, 211, 0.5), rgba(251, 207, 232, 0.4))',
        animationDelay: '2s'
      }}></div>

      {/* Custom styled animated emojis based precisely on the generated preview image */}
      
      {/* 1. Heart with sparkle (Top Left) */}
      <div className="absolute animate-bounce opacity-80 pointer-events-none" style={{
        top: '25vh', left: '12vw', fontSize: '3rem', animationDuration: '3s', animationDelay: '0s'
      }}>💖</div>

      {/* 2. Tiny pink floating circle (Middle Left) */}
      <div className="absolute rounded-full animate-bounce pointer-events-none" style={{
        top: '55vh', left: '20vw', width: '12px', height: '12px', background: 'rgba(244, 114, 182, 0.7)',
        animationDuration: '3.5s', animationDelay: '0.5s', boxShadow: '0 0 10px rgba(244, 114, 182, 0.5)'
      }}></div>

      {/* 3. Small pink floating circle (Bottom Right) */}
      <div className="absolute rounded-full animate-bounce pointer-events-none" style={{
        top: '85vh', right: '15vw', width: '14px', height: '14px', background: 'rgba(251, 113, 133, 0.6)',
        animationDuration: '4s', animationDelay: '1s', boxShadow: '0 0 10px rgba(251, 113, 133, 0.5)'
      }}></div>

      {/* 4. Ribbon (Top Right) */}
      <div className="absolute animate-bounce opacity-70 pointer-events-none" style={{
        top: '20vh', right: '12vw', fontSize: '3rem', animationDuration: '3.7s', animationDelay: '0.9s'
      }}>🎀</div>

      {/* 5. Two small interlocked hearts (Bottom Right, near form) */}
      <div className="absolute animate-bounce opacity-75 pointer-events-none" style={{
        top: '78vh', right: '25vw', fontSize: '2.5rem', animationDuration: '4s', animationDelay: '1s'
      }}>💕</div>
      
      {/* 6. A faint tiny sparkle near top center */}
      <div className="absolute animate-pulse opacity-60 pointer-events-none" style={{
        top: '15vh', left: '45vw', fontSize: '2rem', animationDuration: '2.5s', animationDelay: '1.2s'
      }}>✨</div>

      {/* --- NEW EMOJIS ADDED TO EMPTIER AREAS (LEFT & RIGHT) --- */}
      <div className="absolute animate-bounce opacity-70 pointer-events-none" style={{
        top: '38vh', left: '4vw', fontSize: '3.5rem', animationDuration: '3.2s', animationDelay: '0.4s'
      }}>🌸</div>
      <div className="absolute animate-bounce opacity-75 pointer-events-none" style={{
        top: '50vh', left: '14vw', fontSize: '2.8rem', animationDuration: '4.1s', animationDelay: '1.5s'
      }}>🦋</div>

      <div className="absolute animate-bounce opacity-70 pointer-events-none" style={{
        top: '38vh', right: '6vw', fontSize: '3.5rem', animationDuration: '3.8s', animationDelay: '0.8s'
      }}>🍰</div>
      <div className="absolute animate-bounce opacity-80 pointer-events-none" style={{
        top: '48vh', right: '14vw', fontSize: '2.8rem', animationDuration: '4.5s', animationDelay: '2.1s'
      }}>🌟</div>

      {/* --- DOWNWARD EMOJIS FOR EXTENDED SCROLLING CONTENT --- */}
      <div className="absolute animate-pulse opacity-60 pointer-events-none" style={{
        top: '45%', left: '10vw', fontSize: '2.5rem', animationDuration: '2.6s', animationDelay: '1.2s'
      }}>🎀</div>
      <div className="absolute animate-bounce opacity-70 pointer-events-none" style={{
        top: '55%', right: '18vw', fontSize: '3rem', animationDuration: '3.8s', animationDelay: '0.5s'
      }}>🌸</div>
      <div className="absolute animate-pulse opacity-75 pointer-events-none" style={{
        top: '65%', left: '8vw', fontSize: '3.2rem', animationDuration: '4.2s', animationDelay: '2s'
      }}>☁️</div>
      <div className="absolute animate-bounce opacity-65 pointer-events-none" style={{
        top: '75%', right: '12vw', fontSize: '2.8rem', animationDuration: '3.5s', animationDelay: '1.1s'
      }}>💖</div>
      <div className="absolute animate-bounce opacity-80 pointer-events-none" style={{
        top: '85%', left: '15vw', fontSize: '2.5rem', animationDuration: '4.5s', animationDelay: '0.8s'
      }}>✨</div>
      <div className="absolute animate-pulse opacity-70 pointer-events-none" style={{
        top: '92%', right: '20vw', fontSize: '3.5rem', animationDuration: '3.1s', animationDelay: '1.7s'
      }}>🦋</div>
      <div className="absolute animate-bounce opacity-65 pointer-events-none" style={{
        top: '97%', left: '25vw', fontSize: '3rem', animationDuration: '4.0s', animationDelay: '0.3s'
      }}>🍰</div>

      {/* Soft light overlay */}
      <div className="fixed inset-0 pointer-events-none" style={{

        background: 'linear-gradient(to bottom, rgba(255,255,255,0.2), transparent, rgba(252, 231, 243, 0.2))'
      }}></div>
    </>
  );
}
