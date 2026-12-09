import React, { useState } from 'react';
import { Course, Lesson } from '../types';
import { PaperClipIcon, XCircleIcon } from './icons';

interface AskInstructorModalProps {
  course: Course;
  lesson: Lesson;
  onClose: () => void;
  onSubmit: (question: string, attachment?: string) => void;
}

const AskInstructorModal: React.FC<AskInstructorModalProps> = ({ course, lesson, onClose, onSubmit }) => {
  const [question, setQuestion] = useState('');
  const [attachment, setAttachment] = useState<File | null>(null);
  const charLimit = 500;

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setAttachment(e.target.files[0]);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (question.trim()) {
      onSubmit(question.trim(), attachment?.name);
    }
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4 backdrop-blur-md">
      <div className="glass rounded-[3rem] shadow-2xl p-10 w-full max-w-lg border border-white/20 animate-scale-in">
        <div className="flex justify-between items-center mb-6">
            <h2 className="text-2xl font-black text-emerald-950 dark:text-white uppercase tracking-tight leading-tight">Expert Query</h2>
            <button onClick={onClose} className="text-gray-400 hover:text-rose-500 transition-colors">
                <XCircleIcon className="w-8 h-8" />
            </button>
        </div>
        <p className="text-xs font-bold text-emerald-600 dark:text-emerald-400/70 mb-8 uppercase tracking-widest leading-relaxed">
            Inquiry regarding <span className="text-emerald-950 dark:text-white font-black">"{lesson.title}"</span> in module <span className="text-emerald-950 dark:text-white font-black">"{course.title}"</span>.
        </p>
        <form onSubmit={handleSubmit} className="space-y-6">
          <div className="space-y-2">
            <textarea
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              maxLength={charLimit}
              rows={5}
              className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-medium outline-none resize-none shadow-sm"
              placeholder="Synthesize your question for the academic staff..."
              required
            />
            <div className="flex justify-between px-2">
                <span className="text-[10px] font-black uppercase text-emerald-500">Academic Inquiry</span>
                <p className="text-[10px] font-black text-emerald-500 uppercase tracking-widest">
                  {question.length} / {charLimit}
                </p>
            </div>
          </div>

          <div>
            <label className="flex items-center space-x-3 px-6 py-4 glass rounded-2xl cursor-pointer hover:bg-white dark:hover:bg-white/10 transition-all border border-emerald-100/30 shadow-sm group">
              <PaperClipIcon className="w-6 h-6 text-emerald-600 group-hover:scale-110 transition-transform" />
              <span className="text-[10px] font-black uppercase tracking-widest text-emerald-700 dark:text-emerald-300">{attachment ? `Encoded: ${attachment.name}` : 'Attach Technical Asset'}</span>
              <input type="file" onChange={handleFileChange} className="hidden" />
            </label>
          </div>

          <div className="flex justify-end space-x-4 pt-6 border-t border-white/10">
            <button
              type="button"
              onClick={onClose}
              className="px-6 py-3 bg-white/50 dark:bg-white/5 text-emerald-900 dark:text-emerald-100 rounded-xl font-black uppercase tracking-widest text-[10px] transition-all hover:bg-white active:scale-95"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={!question.trim()}
              className="px-8 py-3 bg-emerald-600 text-white rounded-xl font-black uppercase tracking-widest text-[10px] hover:bg-emerald-700 disabled:bg-gray-400 active:scale-95 transition-all shadow-xl shadow-emerald-600/20 border border-white/10 backdrop-blur-sm"
            >
              Transmit Query
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default AskInstructorModal;