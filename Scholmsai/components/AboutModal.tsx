
import React, { useState } from 'react';
import { SparklesIcon, UserGroupIcon, ChartBarIcon, BookOpenIcon, AcademicCapIcon, ChatBubbleLeftRightIcon, AdjustmentsIcon, ShieldCheckIcon, ServerIcon, CheckCircleIcon } from './icons';

interface AboutModalProps {
  onClose: () => void;
}

const AboutModal: React.FC<AboutModalProps> = ({ onClose }) => {
  const [activeTab, setActiveTab] = useState<'overview' | 'modules' | 'ooad' | 'compliance'>('overview');

  const ModuleItem = ({ icon: Icon, title, description, technicalDetails }: { icon: any, title: string, description: string, technicalDetails?: string }) => (
    <div className="bg-gray-50 dark:bg-gray-700/50 p-6 rounded-xl border border-gray-200 dark:border-gray-700 hover:shadow-md transition-all">
      <div className="flex items-start mb-4">
        <div className="p-3 bg-white dark:bg-gray-800 rounded-lg mr-4 shadow-sm border border-gray-100 dark:border-gray-600">
             <Icon className="w-8 h-8 text-indigo-600 dark:text-indigo-400" />
        </div>
        <div>
            <h4 className="text-xl font-bold text-gray-900 dark:text-white">{title}</h4>
            <div className="mt-1 h-1 w-12 bg-indigo-500 rounded"></div>
        </div>
      </div>
      <div className="space-y-3">
          <p className="text-gray-700 dark:text-gray-300 leading-relaxed text-justify">
            {description}
          </p>
          {technicalDetails && (
              <div className="mt-3 pt-3 border-t border-gray-200 dark:border-gray-600">
                  <span className="text-xs font-bold uppercase tracking-wider text-gray-500 dark:text-gray-400">Technical Functionality</span>
                  <p className="text-sm text-gray-600 dark:text-gray-400 mt-1 italic">
                      {technicalDetails}
                  </p>
              </div>
          )}
      </div>
    </div>
  );

  return (
    <div className="fixed inset-0 bg-black bg-opacity-70 flex items-center justify-center z-50 p-4 backdrop-blur-sm">
      <div className="bg-white dark:bg-gray-800 rounded-2xl shadow-2xl w-full max-w-5xl max-h-[90vh] overflow-hidden flex flex-col animate-fade-in-up">
        
        {/* Header */}
        <div className="bg-indigo-700 p-6 flex justify-between items-center flex-shrink-0 shadow-md z-10">
          <div className="flex items-center space-x-4 text-white">
            <div className="bg-white/10 p-2 rounded-lg">
                <BookOpenIcon className="w-8 h-8" />
            </div>
            <div>
                <h2 className="text-2xl font-bold tracking-tight">System Documentation</h2>
                <p className="text-indigo-100 text-sm font-medium opacity-90">Smart LMS Prototype Report • Deployment Phase</p>
            </div>
          </div>
          <button onClick={onClose} className="text-white/80 hover:text-white transition-colors bg-white/10 hover:bg-white/20 p-2 rounded-full focus:outline-none focus:ring-2 focus:ring-white">
            <svg xmlns="http://www.w3.org/2000/svg" className="h-6 w-6" fill="none" viewBox="0 0 24 24" stroke="currentColor">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-gray-200 dark:border-gray-700 bg-gray-50 dark:bg-gray-900 flex-shrink-0 sticky top-0 z-10 overflow-x-auto scrollbar-hide">
             <button 
                onClick={() => setActiveTab('overview')}
                className={`flex-1 min-w-[150px] py-4 text-[10px] sm:text-xs font-black text-center transition-all relative uppercase tracking-widest ${activeTab === 'overview' ? 'text-indigo-600 dark:text-indigo-400 bg-white dark:bg-gray-800 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800/50'}`}
             >
                 1. Abstract
                 {activeTab === 'overview' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-indigo-600"></div>}
             </button>
             <button 
                onClick={() => setActiveTab('modules')}
                className={`flex-1 min-w-[150px] py-4 text-[10px] sm:text-xs font-black text-center transition-all relative uppercase tracking-widest ${activeTab === 'modules' ? 'text-indigo-600 dark:text-indigo-400 bg-white dark:bg-gray-800 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800/50'}`}
             >
                 2. Modules
                 {activeTab === 'modules' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-indigo-600"></div>}
             </button>
             <button 
                onClick={() => setActiveTab('ooad')}
                className={`flex-1 min-w-[150px] py-4 text-[10px] sm:text-xs font-black text-center transition-all relative uppercase tracking-widest ${activeTab === 'ooad' ? 'text-indigo-600 dark:text-indigo-400 bg-white dark:bg-gray-800 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800/50'}`}
             >
                 3. Architecture
                 {activeTab === 'ooad' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-indigo-600"></div>}
             </button>
             <button 
                onClick={() => setActiveTab('compliance')}
                className={`flex-1 min-w-[150px] py-4 text-[10px] sm:text-xs font-black text-center transition-all relative uppercase tracking-widest ${activeTab === 'compliance' ? 'text-indigo-600 dark:text-indigo-400 bg-white dark:bg-gray-800 shadow-sm' : 'text-gray-500 hover:text-gray-700 hover:bg-gray-100 dark:hover:bg-gray-800/50'}`}
             >
                 4. Compliance
                 {activeTab === 'compliance' && <div className="absolute bottom-0 left-0 w-full h-0.5 bg-indigo-600"></div>}
             </button>
        </div>

        {/* Scrollable Content */}
        <div className="overflow-y-auto p-8 flex-1 bg-white dark:bg-gray-800 scroll-smooth">
          
          {activeTab === 'overview' && (
              <div className="space-y-12 animate-fade-in max-w-4xl mx-auto">
                  {/* Abstract Section */}
                  <section>
                      <div className="flex items-center mb-4">
                          <div className="h-8 w-1 bg-indigo-500 rounded-full mr-3"></div>
                          <h3 className="text-3xl font-bold text-gray-900 dark:text-white">Abstract</h3>
                      </div>
                      <div className="bg-indigo-50 dark:bg-indigo-900/10 p-6 rounded-xl border border-indigo-100 dark:border-indigo-800/50">
                        <p className="text-gray-800 dark:text-gray-200 text-lg leading-relaxed text-justify font-medium">
                            The <strong>AI-Enhanced Smart Learning Management System (LMS)</strong> represents a paradigm shift in educational technology, moving from static content delivery to dynamic, personalized learning experiences. By integrating state-of-the-art <strong>Generative Artificial Intelligence (Google Gemini API)</strong> with a robust <strong>React.js</strong> frontend architecture, the system addresses the critical challenge of student engagement in online education. This project automates the role of a private tutor, offering real-time content adaptation based on cognitive profiles (Visual, Auditory, Textual), automated assessment generation, and granular performance analytics. The deployment-ready prototype demonstrates a scalable, secure, and modular solution designed to democratize access to tailored education.
                        </p>
                      </div>
                  </section>

                  {/* Introduction Section */}
                  <section className="space-y-8">
                       <div className="flex items-center mb-6">
                          <div className="h-8 w-1 bg-green-500 rounded-full mr-3"></div>
                          <h3 className="text-3xl font-bold text-gray-900 dark:text-white">Introduction</h3>
                      </div>
                      
                      <div className="space-y-6 text-gray-700 dark:text-gray-300">
                          <div>
                              <h4 className="text-xl font-bold text-gray-900 dark:text-white mb-2">1.1 Background</h4>
                              <p className="leading-relaxed text-justify">
                                  The digital education sector faces a persistent "one-size-fits-all" problem. Traditional Learning Management Systems serve as passive repositories for documents and videos, failing to account for the diverse learning paces, styles, and cognitive needs of individual students.
                              </p>
                          </div>

                          <div>
                              <h4 className="text-xl font-bold text-gray-900 dark:text-white mb-2">1.2 Problem Statement</h4>
                              <p className="leading-relaxed text-justify">
                                  Existing platforms lack the intelligence to adapt. A visual learner struggles with text-heavy documentation, while an advanced student becomes disengaged by elementary explanations. Furthermore, instructors burdened by administrative tasks cannot provide 1:1 mentorship to every student.
                              </p>
                          </div>

                          <div>
                              <h4 className="text-xl font-bold text-gray-900 dark:text-white mb-2">1.3 Proposed Solution: Smart LMS</h4>
                              <p className="leading-relaxed text-justify">
                                  The Smart LMS leverages Large Language Models (LLMs) to create an adaptive feedback loop. The solution encompasses dynamic profiling, real-time content adaptation, and automated corrective assessment loops.
                              </p>
                          </div>
                      </div>
                  </section>
              </div>
          )}

          {activeTab === 'modules' && (
              <div className="space-y-10 animate-fade-in max-w-4xl mx-auto">
                  <div className="border-b border-gray-200 dark:border-gray-700 pb-6">
                      <h3 className="text-3xl font-bold text-gray-900 dark:text-white mb-3">System Modules</h3>
                      <p className="text-gray-600 dark:text-gray-400 text-lg">
                          The Smart LMS is architected using a modular design pattern to ensure scalability and maintainability.
                      </p>
                  </div>

                  <div className="grid grid-cols-1 gap-8">
                      <ModuleItem 
                          icon={UserGroupIcon}
                          title="1. Authentication & RBAC Module"
                          description="Manages user lifecycles and role-based access control for Students, Instructors, and Admins."
                          technicalDetails="Implements secure routing guards and session state management via React Context."
                      />
                      
                      <ModuleItem 
                          icon={SparklesIcon}
                          title="2. AI Adaptation Engine"
                          description="The core differentiator that intercepts static course material to rewrite it in real-time based on learner style."
                          technicalDetails="Utilizes Google Gemini 3 with advanced prompt engineering for stylistic transformation."
                      />

                      <ModuleItem 
                          icon={AdjustmentsIcon}
                          title="3. Assessment & Feedback Module"
                          description="Replaces static exams with AI-generated quizzes that offer deep conceptual reasoning feedback."
                          technicalDetails="Real-time JSON schema validation of AI responses for interactive UI construction."
                      />
                  </div>
              </div>
          )}

          {activeTab === 'ooad' && (
            <div className="space-y-10 animate-fade-in max-w-4xl mx-auto">
                <div className="border-b border-gray-200 dark:border-gray-700 pb-6">
                    <h3 className="text-3xl font-bold text-gray-900 dark:text-white mb-3">Architectural Principles</h3>
                </div>
                
                <div className="space-y-8">
                    <div className="bg-white dark:bg-gray-700/50 p-6 rounded-xl shadow-sm border border-gray-200 dark:border-gray-700">
                        <h4 className="text-xl font-bold text-indigo-600 dark:text-indigo-400 mb-4">Object-Oriented Design</h4>
                        <div className="grid md:grid-cols-2 gap-6">
                            <div>
                                 <h5 className="font-bold text-gray-900 dark:text-white">Encapsulation</h5>
                                 <p className="text-sm text-gray-600 dark:text-gray-300 mt-1">Logic is isolated in Services (geminiService.ts, dataService.ts).</p>
                            </div>
                            <div>
                                 <h5 className="font-bold text-gray-900 dark:text-white">Polymorphism</h5>
                                 <p className="text-sm text-gray-600 dark:text-gray-300 mt-1">Unified UI components adapt behavior based on the logged-in Role.</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
          )}

          {activeTab === 'compliance' && (
              <div className="space-y-12 animate-fade-in max-w-4xl mx-auto">
                  <div className="flex items-center mb-6">
                      <div className="h-8 w-1 bg-purple-500 rounded-full mr-3"></div>
                      <h3 className="text-3xl font-bold text-gray-900 dark:text-white">Statements of Compliance</h3>
                  </div>

                  <div className="grid grid-cols-1 gap-6">
                      <div className="bg-emerald-50 dark:bg-emerald-900/10 p-8 rounded-[2rem] border border-emerald-100 dark:border-emerald-800">
                          <h4 className="text-xl font-black text-emerald-800 dark:text-emerald-400 mb-4 flex items-center">
                              <CheckCircleIcon className="w-6 h-6 mr-2" />
                              AI Ethics Statement
                          </h4>
                          <p className="text-emerald-900 dark:text-emerald-200 leading-relaxed text-justify italic">
                              "We are committed to the responsible deployment of Artificial Intelligence in education. Smart LMS operates on a 'Human-in-the-Loop' philosophy, where AI serves as an augmentative tool rather than a final authority. We continuously monitor for algorithmic bias and ensure transparency by clearly labeling all AI-generated content with the 'Sparkles' indicator."
                          </p>
                      </div>

                      <div className="bg-indigo-50 dark:bg-indigo-900/10 p-8 rounded-[2rem] border border-indigo-100 dark:border-indigo-800">
                          <h4 className="text-xl font-black text-indigo-800 dark:text-indigo-400 mb-4 flex items-center">
                              <ShieldCheckIcon className="w-6 h-6 mr-2" />
                              Data Sovereignty Commitment
                          </h4>
                          <p className="text-indigo-900 dark:text-indigo-200 leading-relaxed text-justify">
                              "Smart LMS ensures that student data is never used to train third-party public foundation models. All inference via Google Gemini is conducted through private, zero-retention API calls, ensuring your intellectual property and learning history remain strictly within the platform's governance framework."
                          </p>
                      </div>

                      <div className="bg-gray-100 dark:bg-gray-700/50 p-8 rounded-[2rem] border border-gray-200 dark:border-gray-600">
                          <h4 className="text-xl font-black text-gray-800 dark:text-gray-300 mb-4 flex items-center">
                              <AcademicCapIcon className="w-6 h-6 mr-2" />
                              Academic Integrity Policy
                          </h4>
                          <p className="text-gray-700 dark:text-gray-400 leading-relaxed text-justify">
                              "The use of AI within this system is designed to foster comprehension, not bypass effort. Adaptive content and voice tutoring are tools to overcome cognitive barriers. Any attempt to use system vulnerabilities to forge completion records or manipulate leaderboard standing is considered a violation of the institutional honor code."
                          </p>
                      </div>
                  </div>
              </div>
          )}

        </div>

        {/* Footer */}
        <div className="bg-gray-100 dark:bg-gray-900 p-5 border-t border-gray-200 dark:border-gray-700 text-right flex justify-between items-center">
            <div className="text-xs text-gray-500 dark:text-gray-400">
                Last Updated: {new Date().toLocaleDateString()} • Version 1.0.0 (Deployment)
            </div>
            <button onClick={onClose} className="px-6 py-2.5 bg-indigo-600 text-white rounded-lg hover:bg-indigo-700 transition-colors shadow-sm font-semibold text-sm">
                Close Report
            </button>
        </div>

      </div>
    </div>
  );
};

export default AboutModal;
