import React from 'react';

export function DarkBackground() {
  return (
    <>
      <div className="absolute inset-0 opacity-20 pointer-events-none">
        <div className="absolute top-0 left-0 w-full h-full bg-[linear-gradient(30deg,#203a43_12%,transparent_12.5%,transparent_87%,#203a43_87.5%,#203a43),linear-gradient(150deg,#203a43_12%,transparent_12.5%,transparent_87%,#203a43_87.5%,#203a43),linear-gradient(30deg,#203a43_12%,transparent_12.5%,transparent_87%,#203a43_87.5%,#203a43),linear-gradient(150deg,#203a43_12%,transparent_12.5%,transparent_87%,#203a43_87.5%,#203a43)] bg-[length:80px_140px] bg-[position:0_0,0_0,40px_70px,40px_70px]"></div>
      </div>

      {/* Floating decorative circles */}
      <div className="fixed top-20 left-10 w-96 h-96 bg-gradient-to-br from-blue-400/20 to-cyan-400/20 rounded-full blur-3xl animate-pulse"></div>
      <div className="fixed top-40 right-20 w-72 h-72 bg-gradient-to-br from-purple-400/20 to-pink-400/20 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '1s' }}></div>
      <div className="fixed bottom-32 left-1/4 w-80 h-80 bg-gradient-to-br from-indigo-400/20 to-blue-400/20 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '2s' }}></div>
      <div className="fixed bottom-20 right-10 w-96 h-96 bg-gradient-to-br from-teal-400/20 to-green-400/20 rounded-full blur-3xl animate-pulse" style={{ animationDelay: '1.5s' }}></div>
      
      {/* Floating shapes */}
      <div className="absolute top-1/4 left-1/4 w-4 h-4 bg-blue-400/40 rounded-full animate-bounce" style={{ animationDuration: '3s', animationDelay: '0s' }}></div>
      <div className="absolute top-1/3 right-1/4 w-6 h-6 bg-purple-400/40 rounded-full animate-bounce" style={{ animationDuration: '4s', animationDelay: '1s' }}></div>
      <div className="absolute bottom-1/3 left-1/3 w-5 h-5 bg-cyan-400/40 rounded-full animate-bounce" style={{ animationDuration: '3.5s', animationDelay: '0.5s' }}></div>
      <div className="absolute top-2/3 right-1/3 w-3 h-3 bg-pink-400/40 rounded-full animate-bounce" style={{ animationDuration: '4.5s', animationDelay: '2s' }}></div>

      {/* Glass morphism overlay */}
      <div className="absolute inset-0 bg-gradient-to-b from-transparent via-transparent to-black/10"></div>
    </>
  );
}
