
import React, { useState, useRef, useEffect } from 'react';
import { connectLiveTutor, createBlob, decode, decodeAudioData } from '../services/liveService';
import { SparklesIcon, XCircleIcon, SpeakerWaveIcon } from './icons';
import { User } from '../types';

interface AIVoiceAssistantProps {
  user: User;
}

const AIVoiceAssistant: React.FC<AIVoiceAssistantProps> = ({ user }) => {
  const [isOpen, setIsOpen] = useState(false);
  const [isConnecting, setIsConnecting] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const [isListening, setIsListening] = useState(false);
  
  const sessionRef = useRef<any>(null);
  const audioContextInRef = useRef<AudioContext | null>(null);
  const audioContextOutRef = useRef<AudioContext | null>(null);
  const audioStreamRef = useRef<MediaStream | null>(null);
  const nextStartTimeRef = useRef<number>(0);
  const sourcesRef = useRef<Set<AudioBufferSourceNode>>(new Set());

  const startSession = async () => {
    setIsConnecting(true);
    try {
      audioStreamRef.current = await navigator.mediaDevices.getUserMedia({ audio: true });
      audioContextInRef.current = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 16000 });
      audioContextOutRef.current = new (window.AudioContext || (window as any).webkitAudioContext)({ sampleRate: 24000 });

      const sessionPromise = connectLiveTutor({
        onopen: () => {
          setIsConnected(true);
          setIsConnecting(false);
          setIsListening(true);
          
          const source = audioContextInRef.current!.createMediaStreamSource(audioStreamRef.current!);
          const scriptProcessor = audioContextInRef.current!.createScriptProcessor(4096, 1, 1);
          
          scriptProcessor.onaudioprocess = (event) => {
            const inputData = event.inputBuffer.getChannelData(0);
            const pcmBlob = createBlob(inputData);
            sessionPromise.then((session) => {
              session.sendRealtimeInput({ media: pcmBlob });
            });
          };
          
          source.connect(scriptProcessor);
          scriptProcessor.connect(audioContextInRef.current!.destination);
        },
        onmessage: async (message) => {
          const base64Audio = message.serverContent?.modelTurn?.parts[0]?.inlineData?.data;
          if (base64Audio && audioContextOutRef.current) {
            nextStartTimeRef.current = Math.max(nextStartTimeRef.current, audioContextOutRef.current.currentTime);
            const audioBuffer = await decodeAudioData(
              decode(base64Audio),
              audioContextOutRef.current,
              24000,
              1
            );
            const source = audioContextOutRef.current.createBufferSource();
            source.buffer = audioBuffer;
            source.connect(audioContextOutRef.current.destination);
            source.addEventListener('ended', () => {
              sourcesRef.current.delete(source);
            });
            source.start(nextStartTimeRef.current);
            nextStartTimeRef.current += audioBuffer.duration;
            sourcesRef.current.add(source);
          }

          if (message.serverContent?.interrupted) {
            sourcesRef.current.forEach(s => s.stop());
            sourcesRef.current.clear();
            nextStartTimeRef.current = 0;
          }
        },
        onerror: (e) => {
          console.error("Live API Error:", e);
          stopSession();
        },
        onclose: () => {
          setIsConnected(false);
          setIsOpen(false);
        }
      }, user.name.split(' (')[0]);

      sessionRef.current = await sessionPromise;
    } catch (err) {
      console.error("Failed to start voice session:", err);
      setIsConnecting(false);
      setIsOpen(false);
      alert("Could not access microphone. Please check permissions.");
    }
  };

  const stopSession = () => {
    if (sessionRef.current) {
      sessionRef.current.close();
      sessionRef.current = null;
    }
    if (audioStreamRef.current) {
      audioStreamRef.current.getTracks().forEach(track => track.stop());
      audioStreamRef.current = null;
    }
    if (audioContextInRef.current) audioContextInRef.current.close();
    if (audioContextOutRef.current) audioContextOutRef.current.close();
    
    setIsConnected(false);
    setIsListening(false);
    setIsOpen(false);
  };

  useEffect(() => {
    return () => {
      if (isConnected) stopSession();
    };
  }, [isConnected]);

  if (!isOpen) {
    return (
      <button
        onClick={() => { setIsOpen(true); startSession(); }}
        className="fixed bottom-8 right-8 bg-indigo-600 hover:bg-indigo-700 text-white p-4 rounded-full shadow-2xl transition-all transform hover:scale-110 z-40 group flex items-center space-x-2"
        title="Talk to AI Study Buddy"
      >
        <SparklesIcon className="w-8 h-8" />
        <span className="max-w-0 overflow-hidden group-hover:max-w-xs transition-all duration-300 font-bold whitespace-nowrap">Voice Tutor</span>
      </button>
    );
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 backdrop-blur-md p-4 animate-fade-in">
      <div className="bg-white dark:bg-gray-800 rounded-[2.5rem] shadow-2xl w-full max-w-sm overflow-hidden flex flex-col items-center text-center p-8 animate-scale-in border border-white/10">
        <div className="flex justify-between w-full mb-6">
          <div className="flex items-center text-indigo-600 dark:text-indigo-400 font-bold">
            <SparklesIcon className="w-5 h-5 mr-2" />
            AI Voice Buddy
          </div>
          <button onClick={stopSession} className="text-gray-400 hover:text-red-500 transition-colors">
            <XCircleIcon className="w-8 h-8" />
          </button>
        </div>

        <div className="relative mb-10">
          <div className={`w-32 h-32 rounded-full flex items-center justify-center bg-indigo-100 dark:bg-indigo-900/30 border-4 border-indigo-600 relative z-10 transition-all duration-500 ${isConnected ? 'scale-110 shadow-[0_0_50px_rgba(79,70,229,0.4)]' : ''}`}>
             {isConnecting ? (
                 <div className="animate-spin h-12 w-12 border-4 border-indigo-600 border-t-transparent rounded-full" />
             ) : (
                 <SpeakerWaveIcon className={`w-16 h-16 text-indigo-600 transition-all ${isConnected ? 'animate-pulse' : ''}`} />
             )}
          </div>
          {isConnected && (
            <div className="absolute inset-0 flex items-center justify-center">
              <div className="w-40 h-40 rounded-full border-2 border-indigo-400 animate-ping opacity-20"></div>
              <div className="w-48 h-48 rounded-full border-2 border-indigo-400 animate-ping opacity-10 [animation-delay:0.5s]"></div>
            </div>
          )}
        </div>

        <h3 className="text-2xl font-bold text-gray-900 dark:text-white mb-2">
            {isConnecting ? 'Connecting...' : isConnected ? 'I\'m Listening...' : 'Disconnected'}
        </h3>
        <p className="text-gray-500 dark:text-gray-400 mb-8 text-sm px-4">
            {isConnecting ? 'Initializing your personal voice session.' : 'Ask me anything about your courses, for tips, or just some motivation!'}
        </p>

        <div className="w-full flex space-x-3">
             <button
                onClick={stopSession}
                className="flex-1 py-4 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-200 rounded-2xl font-bold hover:bg-gray-200 dark:hover:bg-gray-600 transition-colors"
             >
                End Session
             </button>
        </div>
        
        <div className="mt-6 text-[10px] text-gray-400 uppercase tracking-widest font-bold">
            Powered by Gemini Live API
        </div>
      </div>
    </div>
  );
};

export default AIVoiceAssistant;
