import React, { useState } from 'react';
import { Course, Lesson } from '../types';
import { XCircleIcon, PlusIcon, TrashIcon, BookOpenIcon } from './icons';

interface EditCourseModalProps {
  course: Course;
  onClose: () => void;
  onSave: (updatedCourse: Course) => void;
}

const EditCourseModal: React.FC<EditCourseModalProps> = ({ course, onClose, onSave }) => {
  const [title, setTitle] = useState(course.title);
  const [description, setDescription] = useState(course.description);
  const [lessons, setLessons] = useState<Lesson[]>(course.lessons);

  const handleLessonChange = (id: number, field: keyof Lesson, value: string) => {
    setLessons(lessons.map(l => l.id === id ? { ...l, [field]: value } : l));
  };

  const handleAddLesson = () => {
    const newLesson: Lesson = {
      id: Date.now(),
      title: 'New Lesson',
      content: 'Core lesson objectives...',
      type: 'text'
    };
    setLessons([...lessons, newLesson]);
  };

  const handleDeleteLesson = (id: number) => {
    setLessons(lessons.filter(l => l.id !== id));
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    onSave({
      ...course,
      title,
      description,
      lessons
    });
  };

  return (
    <div className="fixed inset-0 bg-black/60 flex items-center justify-center z-50 p-4 backdrop-blur-md">
      <div className="glass rounded-[3rem] shadow-2xl p-10 w-full max-w-4xl max-h-[90vh] overflow-y-auto custom-scrollbar animate-scale-in border border-white/20">
        <div className="flex justify-between items-center mb-10">
            <h2 className="text-3xl font-black text-emerald-950 dark:text-white tracking-tight uppercase">Module Revision</h2>
            <button onClick={onClose} className="text-gray-400 hover:text-rose-500 transition-colors">
                <XCircleIcon className="w-8 h-8" />
            </button>
        </div>

        <form onSubmit={handleSubmit} className="space-y-10">
          <div className="grid grid-cols-1 gap-8">
            <div className="space-y-1">
                <label className="text-[10px] font-black uppercase text-emerald-600 ml-4">Module Label</label>
                <input
                    type="text"
                    value={title}
                    onChange={(e) => setTitle(e.target.value)}
                    className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-bold outline-none shadow-sm"
                    required
                />
            </div>
            <div className="space-y-1">
                <label className="text-[10px] font-black uppercase text-emerald-600 ml-4">Comprehensive Description</label>
                <textarea
                    value={description}
                    onChange={(e) => setDescription(e.target.value)}
                    rows={4}
                    className="w-full glass-input rounded-2xl p-5 text-slate-950 dark:text-white font-medium outline-none resize-none shadow-sm"
                    required
                />
            </div>
          </div>

          <div>
              <div className="flex justify-between items-center mb-6">
                  <h3 className="text-lg font-black text-emerald-950 dark:text-white uppercase tracking-tight">Lesson Sequence</h3>
                  <button type="button" onClick={handleAddLesson} className="flex items-center px-4 py-2 bg-emerald-600/90 text-white rounded-xl text-[10px] font-black uppercase tracking-widest transition-all shadow-lg active:scale-95 border border-white/10 backdrop-blur-sm">
                      <PlusIcon className="w-4 h-4 mr-2" /> Add Module
                  </button>
              </div>
              <div className="space-y-6">
                  {lessons.map((lesson, index) => (
                      <div key={lesson.id} className="glass rounded-[2rem] p-8 shadow-inner border border-white/10 relative overflow-hidden group">
                          <div className="flex justify-between items-center mb-6">
                              <span className="px-4 py-1.5 bg-emerald-500 text-white rounded-lg text-[10px] font-black uppercase tracking-[0.2em] shadow-sm">Sequence {index + 1}</span>
                              <button type="button" onClick={() => handleDeleteLesson(lesson.id)} className="p-2 text-rose-400 hover:text-rose-600 hover:bg-rose-500/10 rounded-xl transition-all">
                                  <TrashIcon className="w-5 h-5" />
                              </button>
                          </div>
                          <div className="grid grid-cols-1 gap-6">
                              <input
                                  type="text"
                                  value={lesson.title}
                                  onChange={(e) => handleLessonChange(lesson.id, 'title', e.target.value)}
                                  className="w-full glass-input rounded-xl p-4 text-sm font-bold text-slate-950 dark:text-white outline-none"
                                  placeholder="Lesson Heading"
                              />
                              <textarea
                                  value={lesson.content}
                                  onChange={(e) => handleLessonChange(lesson.id, 'content', e.target.value)}
                                  rows={6}
                                  className="w-full glass-input rounded-xl p-4 text-sm font-medium text-slate-900 dark:text-gray-100 outline-none resize-none"
                                  placeholder="Detailed educational content..."
                              />
                          </div>
                      </div>
                  ))}
                  {lessons.length === 0 && (
                      <div className="text-center py-20 glass rounded-[2.5rem] border border-dashed border-emerald-200">
                          <BookOpenIcon className="w-16 h-16 text-emerald-200 mx-auto mb-4" />
                          <p className="text-emerald-500 font-black uppercase tracking-widest text-xs">No lessons assigned to this sequence</p>
                      </div>
                  )}
              </div>
          </div>

          <div className="flex justify-end space-x-4 pt-8 border-t border-white/10">
            <button type="button" onClick={onClose} className="px-8 py-4 bg-white/50 dark:bg-white/5 text-emerald-900 dark:text-emerald-100 rounded-2xl font-black uppercase tracking-widest text-[10px] transition-all hover:bg-white active:scale-95">
              Discard Changes
            </button>
            <button type="submit" className="px-12 py-4 bg-emerald-600/90 text-white rounded-2xl font-black uppercase tracking-widest text-[10px] hover:bg-emerald-700 shadow-xl shadow-emerald-500/30 active:scale-95 transition-all border border-white/10 backdrop-blur-sm">
              Commit Revisions
            </button>
          </div>
        </form>
      </div>
    </div>
  );
};

export default EditCourseModal;