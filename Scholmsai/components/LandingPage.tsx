import React, { useState } from 'react';
import { SparklesIcon, AcademicCapIcon, ChartBarIcon, LightBulbIcon, CheckCircleIcon, ArrowRightIcon, UserGroupIcon, AdjustmentsIcon, BookOpenIcon, ChatBubbleLeftRightIcon, ServerIcon, ShieldCheckIcon } from './icons';
import { INITIAL_COURSES } from '../initialData';
import LegalModal, { LegalDocType } from './LegalModal';
import SupportModal from './SupportModal';

interface LandingPageProps {
  onGetStarted: () => void;
}

const LandingPage: React.FC<LandingPageProps> = ({ onGetStarted }) => {
  const [legalDoc, setLegalDoc] = useState<LegalDocType | null>(null);
  const [showSupport, setShowSupport] = useState(false);

  return (
    <div className="min-h-screen bg-emerald-50 dark:bg-emerald-950 text-slate-900 dark:text-emerald-100">
      {/* Navigation Bar */}
      <nav className="fixed top-0 left-0 right-0 z-50 glass">
        <div className="max-w-7xl mx-auto px-6 h-20 flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <div className="w-10 h-10 bg-emerald-600 rounded-xl flex items-center justify-center shadow-lg shadow-emerald-600/20">
              <AcademicCapIcon className="text-white w-6 h-6" />
            </div>
            <span className="text-2xl font-black tracking-tighter">Smart<span className="text-emerald-600">LMS</span></span>
          </div>
          <div className="hidden md:flex items-center space-x-8 text-sm font-bold uppercase tracking-widest text-emerald-700/60 dark:text-emerald-400">
            <a href="#features" className="hover:text-emerald-600 transition-colors">Features</a>
            <a href="#how-it-works" className="hover:text-emerald-600 transition-colors">AI Engine</a>
            <button onClick={() => setShowSupport(true)} className="hover:text-emerald-600 transition-colors">Support</button>
            <button onClick={onGetStarted} className="px-6 py-2.5 bg-emerald-600 text-white rounded-full hover:bg-emerald-700 transition-all shadow-xl shadow-emerald-600/20 active:scale-95">
              Launch App
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="relative pt-44 pb-24 overflow-hidden">
        <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-7xl h-full">
          <div className="absolute top-0 right-0 w-[500px] h-[500px] bg-emerald-500/10 blur-[120px] rounded-full"></div>
          <div className="absolute bottom-0 left-0 w-[400px] h-[400px] bg-rose-500/10 blur-[100px] rounded-full"></div>
        </div>
        
        <div className="max-w-7xl mx-auto px-6 relative z-10">
          <div className="max-w-4xl mx-auto text-center space-y-8 animate-fade-in-up">
            <div className="inline-flex items-center space-x-2 px-4 py-2 bg-emerald-50 dark:bg-emerald-900/30 border border-emerald-100 dark:border-emerald-800 rounded-full">
              <SparklesIcon className="w-5 h-5 text-rose-600 dark:text-rose-400" />
              <span className="text-xs font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-300">Powered by Google Gemini 3</span>
            </div>
            
            <h1 className="text-5xl md:text-7xl font-black tracking-tight leading-[1.1]">
              The LMS that <span className="text-transparent bg-clip-text bg-gradient-to-r from-emerald-600 to-rose-600">Actually Understands</span> You.
            </h1>
            
            <p className="text-xl text-emerald-800 dark:text-emerald-300/80 font-medium max-w-2xl mx-auto leading-relaxed">
              Standard courses fail because every brain is different. Our AI identifies your learning style and rewrites every lesson to match your cognitive profile in real-time.
            </p>
            
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
              <button
                onClick={onGetStarted}
                className="w-full sm:w-auto px-10 py-5 bg-emerald-600 text-white rounded-2xl font-black uppercase tracking-widest text-sm hover:bg-emerald-700 transition-all shadow-2xl shadow-emerald-600/30 active:scale-95 flex items-center justify-center group"
              >
                Start Learning Now
                <ArrowRightIcon className="ml-3 w-5 h-5 group-hover:translate-x-1 transition-transform" />
              </button>
              <button
                onClick={onGetStarted}
                className="w-full sm:w-auto px-10 py-5 glass border border-emerald-200 rounded-2xl font-black uppercase tracking-widest text-sm hover:bg-white/50 text-emerald-700 dark:text-emerald-300 transition-all active:scale-95"
              >
                Explore Courses
              </button>
            </div>
          </div>
        </div>
      </section>

      {/* Stats Section */}
      <section className="py-12 border-y border-emerald-200 dark:border-emerald-800 bg-white/50 dark:bg-emerald-900/50">
        <div className="max-w-7xl mx-auto px-6 grid grid-cols-2 md:grid-cols-4 gap-8">
          {[
            { label: 'Courses Available', val: '40+' },
            { label: 'Student Community', val: '150+' },
            { label: 'Personalized Lessons', val: '10k+' },
            { label: 'AI Accuracy', val: '99%' }
          ].map((stat, i) => (
            <div key={i} className="text-center space-y-1">
              <div className="text-3xl font-black text-emerald-600 dark:text-emerald-400">{stat.val}</div>
              <div className="text-[10px] font-black uppercase tracking-widest text-emerald-400/60">{stat.label}</div>
            </div>
          ))}
        </div>
      </section>

      {/* AI Engine Section (How it works) */}
      <section id="how-it-works" className="py-24 overflow-hidden">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-16 items-center">
            <div className="space-y-8">
              <div className="space-y-4">
                <h2 className="text-xs font-black uppercase tracking-[0.4em] text-emerald-600">The Neural Engine</h2>
                <h3 className="text-4xl md:text-5xl font-black tracking-tight leading-tight">
                  Cognitive Adaptation <br/> <span className="text-rose-600">Infrastructure</span>
                </h3>
                <p className="text-lg text-emerald-800/80 dark:text-emerald-400/80 leading-relaxed font-medium">
                  Smart LMS isn't just a wrapper. It uses a custom middleware layer that communicates with Google Gemini to perform multi-stage semantic transformations.
                </p>
              </div>

              <div className="space-y-6">
                {[
                  { 
                    title: "Dynamic Profiling", 
                    desc: "We build a real-time vector of your learning history, speed, and preferred style (Visual, Analogy, or Technical).",
                    icon: UserGroupIcon
                  },
                  { 
                    title: "Contextual Interception", 
                    desc: "Our engine intercepts static course materials and feeds them through our prompt-engineered pipeline.",
                    icon: ServerIcon
                  },
                  { 
                    title: "Generative Transformation", 
                    desc: "Gemini 3 Flash rewrites content in your specific 'voice', ensuring maximum comprehension and focus.",
                    icon: SparklesIcon
                  }
                ].map((item, i) => (
                  <div key={i} className="flex items-start space-x-5 p-6 rounded-3xl hover:bg-white dark:hover:bg-emerald-900 transition-all border border-transparent hover:border-emerald-100 dark:hover:border-emerald-800 group">
                    <div className="w-12 h-12 rounded-2xl bg-emerald-50 dark:bg-emerald-900/30 flex items-center justify-center flex-shrink-0 group-hover:bg-rose-600 transition-colors">
                      <item.icon className="w-6 h-6 text-emerald-600 group-hover:text-white" />
                    </div>
                    <div>
                      <h4 className="text-lg font-black tracking-tight">{item.title}</h4>
                      <p className="text-emerald-600/70 dark:text-emerald-400/60 text-sm leading-relaxed mt-1">{item.desc}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>

            <div className="relative">
              <div className="absolute -inset-4 bg-emerald-500/10 blur-3xl rounded-full"></div>
              <div className="relative bg-white dark:bg-emerald-900 p-8 rounded-[3rem] border border-emerald-100 dark:border-emerald-800 shadow-2xl space-y-6">
                <div className="flex items-center space-x-3 mb-4">
                  <div className="w-3 h-3 rounded-full bg-rose-400"></div>
                  <div className="w-3 h-3 rounded-full bg-yellow-400"></div>
                  <div className="w-3 h-3 rounded-full bg-emerald-400"></div>
                  <span className="text-[10px] font-black uppercase tracking-widest text-emerald-400/60 ml-2">gemini_engine.log</span>
                </div>
                <div className="font-mono text-sm space-y-4 text-emerald-700 dark:text-emerald-300">
                  <p className="text-rose-600 dark:text-rose-400"># Initializing Cognition Layer...</p>
                  <p className="opacity-70">{'>'} Fetching User Profile: [id:103]</p>
                  <p className="opacity-70">{'>'} Preferred Style: "Visual Analogy"</p>
                  <p className="opacity-70">{'>'} Loading Course: "Neural Networks 101"</p>
                  <p className="text-emerald-600">{'>'} Requesting Gemini-3-Flash-Preview...</p>
                  <div className="p-4 bg-rose-50 dark:bg-emerald-800/40 rounded-xl border border-rose-100 dark:border-emerald-700 italic">
                    "Think of a Neural Network like a library of interconnected scouts. Each scout looks for a specific pattern in the noise..."
                  </div>
                  <p className="text-emerald-600"># Content Adapted Successfully.</p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-24 max-w-7xl mx-auto px-6">
        <div className="text-center mb-16 space-y-4">
          <h2 className="text-xs font-black uppercase tracking-[0.4em] text-emerald-600">The Experience</h2>
          <h3 className="text-4xl font-black tracking-tight">Personalization at every step</h3>
        </div>
        
        <div className="grid grid-cols-1 md:grid-cols-3 gap-8">
          {[
            { 
              icon: AdjustmentsIcon, 
              title: "Adaptive Content", 
              desc: "Are you a visual learner? AI converts text blocks into descriptive mental maps. Prefer technical depth? It dials up the complexity instantly.",
              color: "bg-emerald-500" 
            },
            { 
              icon: SparklesIcon, 
              title: "AI Assessment", 
              desc: "No more static question banks. Gemini generates unique quizzes based strictly on what you just studied, providing 1:1 feedback.",
              color: "bg-rose-500" 
            },
            { 
              icon: ChatBubbleLeftRightIcon, 
              title: "Voice Tutoring", 
              desc: "Don't just read—talk. Our Gemini Live integration allows you to have real-time voice conversations with an AI tutor for doubt clearing.",
              color: "bg-teal-500" 
            }
          ].map((feat, i) => (
            <div key={i} className="group p-10 bg-white dark:bg-emerald-900 rounded-[2.5rem] border border-emerald-100 dark:border-emerald-800 shadow-sm hover:shadow-2xl hover:-translate-y-2 transition-all duration-500">
              <div className={`w-14 h-14 ${feat.color} rounded-2xl flex items-center justify-center mb-8 shadow-lg shadow-inner group-hover:scale-110 transition-transform`}>
                <feat.icon className="text-white w-7 h-7" />
              </div>
              <h4 className="text-2xl font-black mb-4 tracking-tight">{feat.title}</h4>
              <p className="text-emerald-800/70 dark:text-emerald-400/60 leading-relaxed font-medium">{feat.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="pt-24 pb-12 bg-emerald-100 dark:bg-emerald-900">
        <div className="max-w-7xl mx-auto px-6">
          <div className="grid grid-cols-1 md:grid-cols-4 gap-12 mb-16">
            <div className="col-span-1 md:col-span-2 space-y-6">
              <div className="flex items-center space-x-2">
                <div className="w-8 h-8 bg-emerald-600 rounded-lg flex items-center justify-center">
                  <AcademicCapIcon className="text-white w-5 h-5" />
                </div>
                <span className="text-xl font-black tracking-tighter">Smart<span className="text-emerald-600">LMS</span></span>
              </div>
              <p className="text-emerald-700 dark:text-emerald-400/80 max-w-md font-medium">
                The future of education isn't just digital—it's adaptive. Empowering learners through personalized AI guidance.
              </p>
            </div>
            
            <div>
              <h5 className="font-black uppercase tracking-widest text-[10px] text-emerald-500 mb-6">Legal</h5>
              <ul className="space-y-4 text-sm font-bold text-emerald-700 dark:text-emerald-300">
                <li><button onClick={() => setLegalDoc('privacy')} className="hover:text-rose-600 transition-colors">Privacy Policy</button></li>
                <li><button onClick={() => setLegalDoc('terms')} className="hover:text-rose-600 transition-colors">Terms of Use</button></li>
              </ul>
            </div>

            <div>
              <h5 className="font-black uppercase tracking-widest text-[10px] text-emerald-500 mb-6">Connect</h5>
              <ul className="space-y-4 text-sm font-bold text-emerald-700 dark:text-emerald-300">
                <li><a href="https://forms.office.com/r/CwVkyrQ3cZ" target="_blank" className="hover:text-rose-600 transition-colors">Contact HR</a></li>
                <li><button onClick={() => setShowSupport(true)} className="hover:text-rose-600 transition-colors">Support Portal</button></li>
              </ul>
            </div>
          </div>
          
          <div className="pt-8 border-t border-emerald-200 dark:border-emerald-800 flex flex-col md:flex-row justify-between items-center gap-4">
            <p className="text-xs font-black text-emerald-500/60 uppercase tracking-widest">&copy; {new Date().getFullYear()} Smart LMS Engine</p>
          </div>
        </div>
      </footer>

      {legalDoc && (
        <LegalModal type={legalDoc} onClose={() => setLegalDoc(null)} />
      )}
      {showSupport && (
        <SupportModal onClose={() => setShowSupport(false)} />
      )}
    </div>
  );
};

export default LandingPage;