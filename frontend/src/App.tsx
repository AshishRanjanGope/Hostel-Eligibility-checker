import { useState } from 'react';
import { Header } from './components/Header';
import { EligibilityChecker } from './components/EligibilityChecker';
import { GirlsEligibilityChecker } from './components/GirlsEligibilityChecker';
import { NoticeSection } from './components/NoticeSection';
import { DevelopersVision } from './components/DevelopersVision';
import { Footer } from './components/Footer';
import { ResultView } from './components/ResultView';
import { LinkedInPost } from './components/LinkedInPost';
import { DarkBackground } from './components/backgrounds/DarkBackground';
import { LightBackground } from './components/backgrounds/LightBackground';

export default function App() {
  const [resultData, setResultData] = useState<any | null>(null);
  const [mode, setMode] = useState<'boys' | 'girls'>('boys');

  const toggleMode = () => setMode((prev) => (prev === 'boys' ? 'girls' : 'boys'));

  const rootClasses = mode === 'boys' 
    ? "min-h-screen bg-gradient-to-br from-[#0f2027] via-[#203a43] to-[#2c5364] flex flex-col relative overflow-hidden"
    : "min-h-screen bg-gradient-to-br from-pink-50 via-purple-50 to-rose-100 flex flex-col relative overflow-hidden";

  return (
    <div className={rootClasses}>
      {mode === 'boys' ? <DarkBackground /> : <LightBackground />}
      
      <Header mode={mode} toggleMode={toggleMode} />
      
      <main className="container mx-auto px-4 py-12 flex-grow relative z-10 flex flex-col items-center justify-center min-h-[60vh]">
        {resultData ? (
          <ResultView 
            data={resultData} 
            onBack={() => setResultData(null)} 
          />
        ) : (
          <div className="flex flex-col items-center gap-8 w-full animate-fade-in">
            {mode === 'boys' ? (
              <EligibilityChecker onResultFound={(data) => setResultData(data)} />
            ) : (
              <GirlsEligibilityChecker onResultFound={(data) => setResultData(data)} />
            )}
            <NoticeSection />
            <DevelopersVision />
            <LinkedInPost />
          </div>
        )}
      </main>

      <Footer />
    </div>
  );
}