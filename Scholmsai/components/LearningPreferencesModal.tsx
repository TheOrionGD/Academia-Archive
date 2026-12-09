import React, { useState } from 'react';
import { UserPreferences } from '../types';
import { AdjustmentsIcon, XCircleIcon, CheckCircleIcon } from './icons';

interface LearningPreferencesModalProps {
  currentPreferences?: UserPreferences;
  onSave: (prefs: UserPreferences) => void;
  onClose: () => void;
}

const LearningPreferencesModal: React.FC<LearningPreferencesModalProps> = ({ currentPreferences, onSave, onClose }) => {
  const [preferences, setPreferences] = useState<UserPreferences>(currentPreferences || {
    learningLevel: 'Intermediate',
    learningStyle: 'Scenario-based',
    tonePreference: 'Friendly',
    pacePreference: 'Normal'
  });

  const handleChange = (key: keyof UserPreferences, value: string) => {
    setPreferences(prev => ({ ...prev, [key]: value }));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave(preferences);
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4 backdrop-blur-md">
      <div className="glass rounded-[3rem] shadow-2xl p-10 w-full max-w-md border border-white/20 animate-scale-in">
        <div className="flex justify-between items-center mb-8">
          <div className="flex items-center space-x-4">
            <div className="bg-emerald-100 dark:bg-emerald-900/30 p-2.5 rounded-xl shadow-inner border border-emerald-500/20">
                <AdjustmentsIcon className="w-6 h-6 text-emerald-600 dark:text-emerald-400" />
            </div>
            <h2 className="text-2xl font-black text-emerald-950 dark:text-white tracking-tight uppercase">Neural Config</h2>
          </div>
          <button onClick={onClose} className="text-gray-400 hover:text-rose-500 transition-colors">
            <XCircleIcon className="w-8 h-8" />
          </button>
        </div>

        <p className="text-xs font-bold text-emerald-600 dark:text-emerald-400/70 mb-10 uppercase tracking-widest leading-relaxed">
          Calibrate the AI transformation engine to match your cognitive profile.
        </p>

        <form onSubmit={handleSubmit} className="space-y-8">
          {[
              { id: 'learningLevel', label: 'Complexity Level', options: ['Beginner', 'Intermediate', 'Advanced'], sub: ['Simplified', 'Balanced', 'High Depth'] },
              { id: 'learningStyle', label: 'Cognitive Style', options: ['Visual', 'Analogy', 'Step-by-step', 'Scenario-based', 'Technical'], sub: ['Imagery', 'Metaphors', 'Procedural', 'Narrative', 'Pure Logic'] },
              { id: 'tonePreference', label: 'Vocal Persona', options: ['Friendly', 'Formal', 'Concise', 'Detailed', 'Motivational'], sub: ['Encouraging', 'Academic', 'Direct', 'Explanatory', 'Energy'] },
              { id: 'pacePreference', label: 'Neural Velocity', options: ['Slow', 'Normal', 'Fast'], sub: ['Deep Dive', 'Rhythmic', 'Instantaneous'] }
          ].map((field) => (
              <div key={field.id} className="space-y-2">
                <label className="text-[10px] font-black uppercase text-emerald-500 ml-4">{field.label}</label>
                <select
                  value={(preferences as any)[field.id]}
                  onChange={(e) => handleChange(field.id as keyof UserPreferences, e.target.value)}
                  className="w-full glass-input rounded-2xl p-4 text-emerald-950 dark:text-white font-bold appearance-none cursor-pointer outline-none shadow-sm"
                >
                  {field.options.map((opt, idx) => (
                      <option key={opt} value={opt}>{opt} — {field.sub[idx]}</option>
                  ))}
                </select>
              </div>
          ))}

          <div className="pt-8 flex justify-end space-x-4 border-t border-white/10">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-3 bg-white/50 dark:bg-white/5 text-emerald-900 dark:text-emerald-100 rounded-xl font-black uppercase tracking-widest text-[10px] transition-all hover:bg-white"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-8 py-3 bg-emerald-600 text-white rounded-xl font-black uppercase tracking-widest text-[10px] hover:bg-emerald-700 transition-all shadow-xl shadow-emerald-500/20 active:scale-95 border border-white/10 backdrop-blur-sm flex items-center"
            >
              <CheckCircleIcon className="w-5 h-5 mr-3" />
              Update Neurons
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default LearningPreferencesModal;