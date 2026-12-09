import React, { useState } from 'react';
import { Lesson } from '../types';
import { SparklesIcon, XCircleIcon, BookOpenIcon } from './icons';
import { generateCourseOutline } from '../services/geminiService';

interface CreateCourseModalProps {
  onClose: () => void;
  onCreate: (courseData: { title: string; description: string; lessons: Pick<Lesson, 'title' | 'type' | 'content'>[] }) => void;
}

const CreateCourseModal: React.FC<CreateCourseModalProps> = ({ onClose, onCreate }) => {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [lessons, setLessons] = useState<string[]>([]);
  const [loadingOutline, setLoadingOutline] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleGenerateOutline = async () => {
    if (!title) {
        alert("Please enter a course title first.");
        return;
    }
    setLoadingOutline(true);
    setError(null);
    try {
        const outline = await generateCourseOutline(title);
        setLessons(outline);
    } catch (e) {
        setError("Failed to generate course outline. Please try again.");
    } finally {
        setLoadingOutline(false);
    }
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (!title || !description) {
        alert("Please fill in all fields.");
        return;
    }
    const lessonData = lessons.map(lessonTitle => ({
        title: lessonTitle,
        type: 'text' as 'text',
        content: `Introduction to ${lessonTitle}.`
    }));
    onCreate({ title, description, lessons: lessonData });
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4 backdrop-blur-md">
      <div className="glass rounded-[3rem] shadow-2xl p-10 w-full max-w-2xl max-h-[90vh] overflow-y-auto custom-scrollbar animate-scale-in border border-white/20">
        <div className="flex justify-between items-center mb-8">
            <h2 className="text-3xl font-black text-emerald-950 dark:text-white tracking-tight uppercase">New Module</h2>
            <button onClick={onClose} className="text-gray-400 hover:text-rose-500 transition-colors">
                <XCircleIcon className="w-8 h-8" />
            </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-8">
          <div className="space-y-2">
            <label htmlFor="title" className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-600 ml-4">Module Identifier</label>
            <input
              type="text"
              id="title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-bold outline-none"
              placeholder="e.g. Advanced Quantum Computing"
              required
            />
          </div>
          <div className="space-y-2">
            <label htmlFor="description" className="text-[10px] font-black uppercase tracking-[0.2em] text-emerald-600 ml-4">Module Synopsis</label>
            <textarea
              id="description"
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              rows={4}
              className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-medium outline-none resize-none"
              placeholder="Briefly describe the learning objectives..."
              required
            />
          </div>

          <div className="glass p-8 rounded-[2rem] shadow-inner border border-white/10">
             <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center mb-6 gap-4">
                <h3 className="text-lg font-black text-emerald-950 dark:text-white uppercase tracking-tight">Curriculum Outline</h3>
                <button
                    type="button"
                    onClick={handleGenerateOutline}
                    disabled={!title || loadingOutline}
                    className="flex items-center space-x-3 px-6 py-3 bg-emerald-600/90 hover:bg-emerald-600 text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all shadow-xl active:scale-95 backdrop-blur-sm border border-white/20 disabled:opacity-50"
                >
                    <SparklesIcon className="w-4 h-4" />
                    <span>{loadingOutline ? 'Drafting...' : 'AI Generate'}</span>
                </button>
             </div>
             
             {loadingOutline && (
                 <div className="space-y-3 animate-pulse">
                     <div className="h-4 bg-white/20 rounded-full w-3/4"></div>
                     <div className="h-4 bg-white/20 rounded-full w-full"></div>
                     <div className="h-4 bg-white/20 rounded-full w-5/6"></div>
                 </div>
             )}

             {error && (
                 <div className="flex items-center text-rose-500 text-xs font-bold mt-2 bg-rose-500/10 p-4 rounded-xl backdrop-blur-sm border border-rose-500/20">
                     <XCircleIcon className="w-5 h-5 mr-3" />
                     {error}
                 </div>
             )}

             {!loadingOutline && !error && lessons.length > 0 && (
                <ul className="space-y-4">
                    {lessons.map((lesson, index) => (
                        <li key={index} className="flex items-center text-emerald-900 dark:text-emerald-100 font-bold bg-white/30 dark:bg-white/5 p-4 rounded-xl border border-white/20">
                            <span className="w-6 h-6 flex items-center justify-center bg-emerald-500 text-white rounded-lg text-[10px] mr-4 shadow-sm font-black">{index + 1}</span>
                            {lesson}
                        </li>
                    ))}
                </ul>
             )}
             {!loadingOutline && !error && lessons.length === 0 && (
                <div className="text-center py-6 opacity-40">
                    <BookOpenIcon className="w-12 h-12 mx-auto mb-2" />
                    <p className="text-xs font-bold uppercase tracking-widest">Outline pending...</p>
                </div>
             )}
          </div>
          
          <div className="flex justify-end space-x-4 pt-6 border-t border-white/10">
            <button
              type="button"
              onClick={onClose}
              className="px-8 py-4 bg-white/50 dark:bg-white/5 text-emerald-900 dark:text-emerald-100 rounded-2xl font-black uppercase tracking-widest text-[10px] transition-all hover:bg-white active:scale-95"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="px-10 py-4 bg-emerald-600/90 text-white rounded-2xl font-black uppercase tracking-widest text-[10px] hover:bg-emerald-700 shadow-xl shadow-emerald-500/30 active:scale-95 transition-all border border-white/10 backdrop-blur-sm"
            >
              Initialize Module
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default CreateCourseModal;