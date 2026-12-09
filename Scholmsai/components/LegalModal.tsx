
import React from 'react';
import { XCircleIcon, ShieldCheckIcon, BookOpenIcon, ServerIcon, CheckCircleIcon, InformationCircleIcon } from './icons';

export type LegalDocType = 'privacy' | 'terms' | 'cookies';

interface LegalModalProps {
  type: LegalDocType;
  onClose: () => void;
}

const LegalModal: React.FC<LegalModalProps> = ({ type, onClose }) => {
  
  const getContent = () => {
    switch (type) {
      case 'privacy':
        return {
          title: 'Privacy & Data Governance Policy',
          icon: <ShieldCheckIcon className="w-8 h-8 text-indigo-600" />,
          content: (
            <div className="space-y-6 text-gray-700 dark:text-gray-300 pb-10">
              <div className="bg-indigo-50 dark:bg-indigo-900/20 p-4 rounded-xl border border-indigo-100 dark:border-indigo-800 flex items-start">
                  <InformationCircleIcon className="w-6 h-6 text-indigo-600 dark:text-indigo-400 mr-3 flex-shrink-0 mt-0.5" />
                  <p className="text-sm font-medium leading-relaxed">
                      <strong>Deployment Notice:</strong> This platform utilizes Generative AI. We prioritize your privacy through strict data-handling protocols in accordance with global standards (GDPR/CCPA/FERPA).
                  </p>
              </div>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white flex items-center">
                      <span className="w-1.5 h-6 bg-indigo-600 rounded-full mr-3"></span>
                      1. Data Collection & Taxonomy
                  </h4>
                  <p className="leading-relaxed">We collect three categories of data to facilitate adaptive learning:</p>
                  <ul className="list-disc pl-6 space-y-2">
                      <li><strong>Identity Data:</strong> Name, username, and professional role (RBAC identification).</li>
                      <li><strong>Behavioral Telemetry:</strong> Course completion rates, quiz performance metrics, and "Time-on-Task" analytics.</li>
                      <li><strong>Cognitive Profile:</strong> Learning style preferences (Visual/Analogy/Technical) used to weight the AI personalization engine.</li>
                  </ul>
              </section>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white flex items-center">
                      <span className="w-1.5 h-6 bg-indigo-600 rounded-full mr-3"></span>
                      2. AI Processing Disclosures
                  </h4>
                  <p className="leading-relaxed">Your data is processed by the <strong>Google Gemini API</strong> for the following purposes:</p>
                  <ul className="list-disc pl-6 space-y-2">
                      <li><strong>Content Adaptation:</strong> Transformation of static educational text into your preferred cognitive format.</li>
                      <li><strong>Dynamic Assessment:</strong> Generation of unit-specific quizzes based on current lesson state.</li>
                      <li><strong>Performance Feedback:</strong> Analysis of incorrect answers to provide personalized remedial logic.</li>
                  </ul>
                  <p className="text-sm italic">Note: PII (Personally Identifiable Information) is minimized before transmission to third-party inference engines.</p>
              </section>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white flex items-center">
                      <span className="w-1.5 h-6 bg-indigo-600 rounded-full mr-3"></span>
                      3. Data Retention & Sovereignty
                  </h4>
                  <p className="leading-relaxed">
                      Learning progress is stored within our secure cloud database (MongoDB Atlas). Users retain the right to request a complete "Data Purge" via the System Admin portal. Educational records are maintained for the duration of the active enrollment cycle.
                  </p>
              </section>

              <div className="pt-6 border-t border-gray-100 dark:border-gray-800 text-xs text-gray-500 text-center">
                  Last Updated: {new Date().toLocaleDateString()} • Version 2.4.0 (AI Policy Addendum)
              </div>
            </div>
          )
        };
      case 'terms':
        return {
          title: 'Terms of Service & Academic Use',
          icon: <BookOpenIcon className="w-8 h-8 text-indigo-600" />,
          content: (
            <div className="space-y-6 text-gray-700 dark:text-gray-300 pb-10">
              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white">1. Acceptable Use of AI Features</h4>
                  <p className="leading-relaxed">Users agree to utilize AI tutoring features (Voice/Text) for academic enhancement only. Manipulation of the AI engine to generate non-educational, offensive, or malicious content is strictly prohibited and results in immediate account suspension.</p>
              </section>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white">2. Academic Integrity Statement</h4>
                  <p className="leading-relaxed">The "AI Summary" and "Adaptive Mode" are learning aids, not substitutes for primary source evaluation. Students are responsible for the factual accuracy of their final assessments. Smart LMS is not liable for errors in machine-generated content.</p>
              </section>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white">3. Intellectual Property Rights</h4>
                  <p className="leading-relaxed">Core curriculum content remains the property of the assigning Instructor. Personalized "Adaptive Content" is licensed to the individual Student for personal educational use only and may not be redistributed.</p>
              </section>

              <section className="space-y-3">
                  <h4 className="text-lg font-bold text-gray-900 dark:text-white">4. Certification Validity</h4>
                  <p className="leading-relaxed">Smart LMS certificates verify the completion of AI-proctored units. Their recognition by external institutions is at the sole discretion of those third parties.</p>
              </section>
            </div>
          )
        };
      case 'cookies':
        return {
          title: 'System Preference & Cookie Policy',
          icon: <ServerIcon className="w-8 h-8 text-indigo-600" />,
          content: (
            <div className="space-y-6 text-gray-700 dark:text-gray-300 pb-10">
              <p className="leading-relaxed font-medium">Smart LMS uses standard browser technologies to maintain your personalized session.</p>
              
              <div className="grid grid-cols-1 gap-4">
                  <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700">
                      <h5 className="font-bold text-gray-900 dark:text-white mb-1">Essential Session Cookies</h5>
                      <p className="text-sm">Maintains your Role-Based Access state. These are required for the LMS to function.</p>
                  </div>
                  <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700">
                      <h5 className="font-bold text-gray-900 dark:text-white mb-1">Preference Storage (LocalStorage)</h5>
                      <p className="text-sm">Remembers your Dark Mode setting, UI scaling, and Voice Persona preferences.</p>
                  </div>
                  <div className="p-4 bg-gray-50 dark:bg-gray-800 rounded-xl border border-gray-100 dark:border-gray-700">
                      <h5 className="font-bold text-gray-900 dark:text-white mb-1">AI Context Cache</h5>
                      <p className="text-sm">Temporarily caches adaptive lesson content to reduce redundant API calls and lower carbon footprint.</p>
                  </div>
              </div>
            </div>
          )
        };
      default:
        return { title: '', icon: null, content: null };
    }
  };

  const { title, icon, content } = getContent();

  return (
    <div className="fixed inset-0 bg-gray-900/70 backdrop-blur-md flex items-center justify-center z-[100] p-4 animate-fade-in">
      <div className="bg-white dark:bg-gray-900 rounded-[2.5rem] shadow-2xl w-full max-w-2xl max-h-[85vh] flex flex-col animate-scale-in border border-white/20">
        
        {/* Header */}
        <div className="flex justify-between items-center px-10 pt-10 pb-6">
          <div className="flex items-center space-x-4">
            <div className="bg-indigo-50 dark:bg-indigo-900/30 p-3 rounded-2xl">
                {icon}
            </div>
            <h2 className="text-2xl font-black text-gray-900 dark:text-white tracking-tight leading-tight">{title}</h2>
          </div>
          <button 
            onClick={onClose} 
            className="text-gray-400 hover:text-gray-600 dark:text-gray-500 dark:hover:text-gray-300 transition-all p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-800"
          >
            <XCircleIcon className="w-8 h-8" />
          </button>
        </div>

        {/* Content */}
        <div className="px-10 overflow-y-auto flex-1 custom-scrollbar">
          {content}
        </div>

        {/* Footer */}
        <div className="px-10 py-8 border-t border-gray-100 dark:border-gray-800 bg-gray-50/50 dark:bg-gray-950/50 rounded-b-[2.5rem] flex justify-end items-center">
           <div className="hidden sm:flex items-center text-xs text-gray-400 font-bold uppercase tracking-widest mr-auto">
               <CheckCircleIcon className="w-4 h-4 text-emerald-500 mr-2" />
               Compliance Verified
           </div>
           <button 
            onClick={onClose}
            className="px-8 py-3 bg-indigo-600 text-white font-bold rounded-2xl hover:bg-indigo-700 transition-all shadow-lg shadow-indigo-600/20 active:scale-95 text-sm uppercase tracking-widest"
          >
            Acknowledge
          </button>
        </div>
      </div>
    </div>
  );
};

export default LegalModal;
