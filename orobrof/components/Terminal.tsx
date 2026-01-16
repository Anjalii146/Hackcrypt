'use client';

import { useEffect, useRef, useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { Terminal as TerminalIcon } from 'lucide-react';

interface TerminalLog {
    id: string;
    message: string;
    type: 'CRITICAL' | 'SUCCESS' | 'INFO' | 'MINT';
    timestamp: number;
}

interface TerminalProps {
    logs: TerminalLog[];
}

function TypewriterText({ text, onComplete }: { text: string; onComplete?: () => void }) {
    const [displayText, setDisplayText] = useState('');
    const [currentIndex, setCurrentIndex] = useState(0);

    useEffect(() => {
        if (currentIndex < text.length) {
            const timeout = setTimeout(() => {
                setDisplayText(prev => prev + text[currentIndex]);
                setCurrentIndex(prev => prev + 1);
            }, 15); // Faster typing - 15ms per character
            return () => clearTimeout(timeout);
        } else if (onComplete) {
            onComplete();
        }
    }, [currentIndex, text, onComplete]);

    return <span>{displayText}</span>;
}

export function Terminal({ logs }: TerminalProps) {
    const scrollRef = useRef<HTMLDivElement>(null);
    const [visibleLogs, setVisibleLogs] = useState<TerminalLog[]>([]);

    useEffect(() => {
        if (logs.length > visibleLogs.length) {
            const newLog = logs[logs.length - 1];
            setVisibleLogs(prev => [...prev, newLog]);
        }
    }, [logs, visibleLogs.length]);

    // Auto-scroll to bottom when new logs arrive
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [visibleLogs]);

    const getLogColor = (type: TerminalLog['type']) => {
        switch (type) {
            case 'CRITICAL':
                return 'text-danger';
            case 'SUCCESS':
                return 'text-success';
            case 'MINT':
                return 'text-yellow-400';
            default:
                return 'text-glow';
        }
    };

    const getLogPrefix = (type: TerminalLog['type']) => {
        switch (type) {
            case 'CRITICAL':
                return '[CRITICAL]';
            case 'SUCCESS':
                return '[SUCCESS]';
            case 'MINT':
                return '[MINTING PROOF]';
            default:
                return '[INFO]';
        }
    };

    const getLogShadow = (type: TerminalLog['type']) => {
        switch (type) {
            case 'CRITICAL':
                return '0 0 5px #ef4444';
            case 'SUCCESS':
                return '0 0 5px #22c55e'; // Green neon glow
            case 'MINT':
                return '0 0 5px #eab308';
            default:
                return '0 0 5px #a78bfa';
        }
    };

    return (
        <div
            className="bg-panel/80 backdrop-blur-xl border border-primary/20 rounded-lg p-4 font-mono text-sm"
            style={{
                background: 'linear-gradient(to bottom, rgba(15, 11, 30, 0.95), rgba(3, 0, 20, 0.98))',
                boxShadow: '0 0 15px rgba(124, 58, 237, 0.5), inset 0 0 15px rgba(124, 58, 237, 0.1)'
            }}
        >
            <div className="flex items-center gap-2 mb-4 pb-3 border-b border-primary/20">
                <TerminalIcon className="w-5 h-5 text-primary" />
                <h3 className="text-lg font-bold text-primary">TERMINAL OF TRUTH</h3>
                <div className="flex-1" />
                <div className="flex gap-2">
                    <div className="w-3 h-3 rounded-full bg-danger" />
                    <div className="w-3 h-3 rounded-full bg-yellow-400" />
                    <div className="w-3 h-3 rounded-full bg-success" />
                </div>
            </div>

            <div
                ref={scrollRef}
                className="h-64 overflow-y-auto space-y-2 pr-2"
                style={{
                    scrollbarWidth: 'thin',
                    scrollbarColor: 'rgba(124, 58, 237, 0.3) transparent'
                }}
            >
                <AnimatePresence mode="popLayout">
                    {visibleLogs.map((log, index) => (
                        <motion.div
                            key={log.id}
                            initial={{ opacity: 0, x: -20 }}
                            animate={{ opacity: 1, x: 0 }}
                            transition={{ duration: 0.3 }}
                            className={`${getLogColor(log.type)} font-mono text-xs leading-relaxed`}
                            style={{
                                textShadow: getLogShadow(log.type)
                            }}
                        >
                            <span className="text-glow/40">
                                {new Date(log.timestamp).toLocaleTimeString()}
                            </span>
                            {' '}
                            <span className="font-bold">{getLogPrefix(log.type)}</span>
                            {' '}
                            {index === visibleLogs.length - 1 ? (
                                <TypewriterText text={log.message} />
                            ) : (
                                <span>{log.message}</span>
                            )}
                        </motion.div>
                    ))}
                </AnimatePresence>
            </div>
        </div>
    );
}
