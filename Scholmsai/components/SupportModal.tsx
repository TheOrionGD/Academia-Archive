import React, { useState, useRef, useEffect } from 'react';
import { XCircleIcon, SparklesIcon, ArrowRightIcon, InformationCircleIcon } from './icons';
import { getSupportAIResponse } from '../services/geminiService';

interface SupportModalProps {
    onClose: () => void;
}

interface Message {
    text: string;
    isAi: boolean;
    timestamp: Date;
}

const SupportModal: React.FC<SupportModalProps> = ({ onClose }) => {
    const [messages, setMessages] = useState<Message[]>([
        { 
            text: "Hello! I am the Smart LMS Technical Assistant. How can I help you navigate our AI features or manage your account today?", 
            isAi: true, 
            timestamp: new Date() 
        }
    ]);
    const [input, setInput] = useState('');
    const [isTyping, setIsTyping] = useState(false);
    const scrollRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: 'smooth' });
    }, [messages, isTyping]);

    const handleSend = async (e: React.FormEvent) => {
        e.preventDefault();
        if (!input.trim() || isTyping) return;

        const userMsg = input.trim();
        setMessages(prev => [...prev, { text: userMsg, isAi: false, timestamp: new Date() }]);
        setInput('');
        setIsTyping(true);

        try {
            const aiResponse = await getSupportAIResponse(userMsg);
            setMessages(prev => [...prev, { text: aiResponse, isAi: true, timestamp: new Date() }]);
        } catch (error) {
            setMessages(prev => [...prev, { 
                text: "I'm having trouble connecting to the system right now. Please try again or contact us via email.", 
                isAi: true, 
                timestamp: new Date() 
            }]);
        } finally {
            setIsTyping(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-gray-900/60 backdrop-blur-md flex items-center justify-center z-[100] p-4 animate-fade-in">
            <div className="glass rounded-[3rem] shadow-2xl w-full max-w-2xl h-[80vh] flex flex-col animate-scale-in border border-white/20 overflow-hidden">
                
                {/* Header */}
                <div className="bg-emerald-600/90 backdrop-blur-md p-8 flex justify-between items-center text-white border-b border-white/10">
                    <div className="flex items-center space-x-4">
                        <div className="bg-white/20 p-3 rounded-2xl backdrop-blur-md border border-white/30 shadow-inner">
                            <SparklesIcon className="w-8 h-8 text-white" />
                        </div>
                        <div>
                            <h2 className="text-2xl font-black tracking-tight uppercase">AI Support Hub</h2>
                            <p className="text-emerald-100 text-[10px] font-black opacity-90 uppercase tracking-[0.2em] mt-1">Real-time Technical Insight</p>
                        </div>
                    </div>
                    <button onClick={onClose} className="text-white/70 hover:text-white transition-all bg-white/10 hover:bg-white/20 p-2 rounded-full border border-white/10">
                        <XCircleIcon className="w-8 h-8" />
                    </button>
                </div>

                {/* Chat Area */}
                <div 
                    ref={scrollRef}
                    className="flex-1 overflow-y-auto p-8 space-y-6 bg-transparent custom-scrollbar"
                >
                    {messages.map((msg, i) => (
                        <div key={i} className={`flex ${msg.isAi ? 'justify-start' : 'justify-end'} animate-fade-in-up`}>
                            <div className={`max-w-[85%] p-6 rounded-[2rem] shadow-sm backdrop-blur-md border ${
                                msg.isAi 
                                    ? 'bg-white/70 dark:bg-slate-800/60 text-slate-900 dark:text-gray-100 rounded-bl-none border-white/40 dark:border-white/5' 
                                    : 'bg-emerald-600/90 text-white rounded-br-none border-white/10 shadow-lg shadow-emerald-500/10'
                            }`}>
                                <p className="text-[15px] leading-relaxed whitespace-pre-wrap font-medium">{msg.text}</p>
                                <span className={`text-[9px] font-black uppercase tracking-widest block mt-3 ${msg.isAi ? 'text-emerald-600 dark:text-emerald-400' : 'text-emerald-100'}`}>
                                    {msg.timestamp.toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' })}
                                </span>
                            </div>
                        </div>
                    ))}
                    {isTyping && (
                        <div className="flex justify-start animate-fade-in">
                            <div className="bg-white/50 dark:bg-white/5 backdrop-blur-md p-4 rounded-2xl rounded-bl-none shadow-inner flex items-center space-x-2 border border-white/20">
                                <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce [animation-delay:-0.3s]"></div>
                                <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce [animation-delay:-0.15s]"></div>
                                <div className="w-2 h-2 bg-emerald-500 rounded-full animate-bounce"></div>
                            </div>
                        </div>
                    )}
                </div>

                {/* Quick Info Box */}
                <div className="px-8 py-4 bg-white/20 dark:bg-black/20 border-t border-white/10 flex items-center backdrop-blur-md">
                    <InformationCircleIcon className="w-5 h-5 text-emerald-500 mr-3" />
                    <p className="text-[10px] text-emerald-700 dark:text-emerald-300 font-black uppercase tracking-widest">
                        Hint: You can ask about course navigation or profile personalization.
                    </p>
                </div>

                {/* Input Area */}
                <form onSubmit={handleSend} className="p-8 bg-white/40 dark:bg-black/20 border-t border-white/10 flex items-center space-x-4 backdrop-blur-xl">
                    <input
                        type="text"
                        value={input}
                        onChange={(e) => setInput(e.target.value)}
                        placeholder="Inquire system status..."
                        className="flex-1 glass-input rounded-2xl px-6 py-5 outline-none font-bold text-slate-950 dark:text-white placeholder-emerald-400/70"
                    />
                    <button 
                        type="submit"
                        disabled={!input.trim() || isTyping}
                        className="bg-emerald-600/90 hover:bg-emerald-600 text-white p-5 rounded-2xl transition-all shadow-xl shadow-emerald-500/20 disabled:bg-gray-400 active:scale-95 border border-white/10 backdrop-blur-sm"
                    >
                        <ArrowRightIcon className="w-6 h-6" />
                    </button>
                </form>
            </div>
        </div>
    );
};

export default SupportModal;