'use client';

import { useEffect, useRef } from 'react';

export default function BlueAgentTerminal({ logs }: { logs: string[] }) {
    const terminalRef = useRef<HTMLDivElement>(null);

    useEffect(() => {
        if (terminalRef.current) {
            terminalRef.current.scrollTop = terminalRef.current.scrollHeight;
        }
    }, [logs]);

    return (
        <div className="bg-gray-900 rounded-lg border border-blue-500/30 overflow-hidden shadow-xl">
            <div className="bg-blue-900/20 px-4 py-2 border-b border-blue-500/30">
                <h3 className="font-mono text-blue-400 font-bold">🔵 BLUE AGENT (SysAdmin)</h3>
            </div>
            <div
                ref={terminalRef}
                className="p-4 h-64 overflow-y-auto terminal text-sm text-blue-300 space-y-1"
            >
                {logs.length === 0 ? (
                    <div className="text-gray-500">⏳ Awaiting defense activation...</div>
                ) : (
                    logs.map((log, idx) => (
                        <div key={idx} className="flex items-start space-x-2">
                            <span className="text-gray-600">[{new Date().toLocaleTimeString()}]</span>
                            <span>{log}</span>
                        </div>
                    ))
                )}
            </div>
        </div>
    );
}
