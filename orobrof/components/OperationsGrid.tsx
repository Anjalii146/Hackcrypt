'use client';

import { Terminal, Shield, FileDiff, Link as LinkIcon, Lock, Unlock, Download } from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';
import { useState, useEffect, useRef } from 'react';

// Mock Data for Red Agent
const RED_LOGS = [
    '[14:30:00] > Initializing Strix Scanner v2.4...',
    '[14:30:02] > Target Identified: 192.168.1.105 (JuiceShop)',
    '[14:30:05] > Scanning ports... [22, 80, 443, 3000] OPEN',
    '[14:30:10] > [!] VULNERABILITY DETECTED: SQL Injection (High)',
    '[14:30:12] > Exploiting parameter ?user=',
    "[14:30:15] > Payload: ' OR 1=1 --",
    '[14:30:18] > Access Granted. Dumping User Table...',
];

// Mock Data for Blue Agent
const BLUE_LOGS = [
    '[14:30:00] > Monitoring Network Traffic...',
    '[14:30:01] > Anomaly Detected: High volume of requests from IP 10.0.0.5',
    '[14:30:03] > Threat detected via MCP Protocol.',
    '[14:30:05] > Analyzing Attack Vector: SQLi',
    '[14:30:08] > WAF Bypass attempt confirmed.',
    '[14:30:10] > Generating Patch... (Confidence: 99.8%)',
    '[14:30:12] > [✓] Patch Applied to /src/login.py',
    '[14:30:15] > Blocking IP 10.0.0.5...',
];

// Mock Data for Blockchain Ledger
const LEDGER_DATA = [
    { time: '14:32:01', action: 'VULN_DETECT', gas: '0.00 WEIL', tx: '0x8a...f2', status: 'CONFIRMED' },
    { time: '14:32:03', action: 'ANALYSIS', gas: '12.4 WEIL', tx: '0x3b...a8', status: 'PENDING' },
    { time: '14:32:05', action: 'PATCH_MINT', gas: '42.0 WEIL', tx: '0x1c...9b', status: 'CONFIRMED' },
    { time: '14:32:08', action: 'DEPLOY', gas: '155.2 WEIL', tx: '0x9d...c4', status: 'CONFIRMED' },
];

export default function OperationsGrid() {
    const [redLogs, setRedLogs] = useState<string[]>(RED_LOGS);
    const [blueLogs, setBlueLogs] = useState<string[]>(BLUE_LOGS);
    const [ledgerData, setLedgerData] = useState(LEDGER_DATA);
    const [reportUrl, setReportUrl] = useState<string | null>(null);
    const [fixDiff, setFixDiff] = useState<any>(null); // Dynamic fix data

    useEffect(() => {
        const fetchData = async () => {
            try {
                const response = await fetch('http://localhost:8000/status');
                if (response.ok) {
                    const data = await response.json();

                    if (data.red_log) {
                        setRedLogs(prev => [...prev.slice(-6), data.red_log]);
                    }
                    if (data.blue_log) {
                        setBlueLogs(prev => [...prev.slice(-6), data.blue_log]);
                    }
                    if (data.ledger_entry) {
                        setLedgerData(prev => [...prev.slice(-3), data.ledger_entry]);
                    }
                    if (data.latest_report_url) {
                        setReportUrl(data.latest_report_url);
                    }
                    if (data.current_fix_diff) {
                        setFixDiff(data.current_fix_diff);
                    }
                }
            } catch (error) {
                console.error("Failed to fetch agent status", error);
            }
        };

        const interval = setInterval(fetchData, 1000); // Poll every 1 second
        return () => clearInterval(interval);
    }, []);

    return (
        <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-4 gap-6 w-full max-w-7xl mx-auto">

            {/* Quadrant 1: Red Agent Terminal */}
            <AgentTerminal
                title="RED AGENT (STRIX) - LIVE LOGS"
                icon={<Terminal className="w-4 h-4 text-red-500" />}
                logs={redLogs}
                color="red"
            />

            {/* Quadrant 2: Blue Agent Terminal */}
            <AgentTerminal
                title="BLUE AGENT (SYSADMIN) - DEFENSE LOGS"
                icon={<Shield className="w-4 h-4 text-blue-500" />}
                logs={blueLogs}
                color="blue"
            />

            {/* Quadrant 3: Code Patch "Diff" View */}
            <CodeDiffView diffData={fixDiff} />

            {/* Report Download Button (Floating or Integrated) */}
            <AnimatePresence>
                {reportUrl && (
                    <motion.a
                        initial={{ opacity: 0, y: 20 }}
                        animate={{ opacity: 1, y: 0 }}
                        exit={{ opacity: 0, y: 20 }}
                        href={reportUrl}
                        download
                        className="fixed bottom-8 right-8 bg-blue-600 hover:bg-blue-500 text-white px-6 py-3 rounded-full font-bold shadow-lg shadow-blue-500/30 flex items-center gap-2 z-50 border border-blue-400"
                    >
                        <Download className="w-5 h-5" />
                        DOWNLOAD FULL SECURITY REPORT
                    </motion.a>
                )}
            </AnimatePresence>

            {/* Quadrant 4: Blockchain Audit Ledger */}
            <BlockchainLedger data={ledgerData} />

        </div>
    );
}

// Sub-component for Terminals
function AgentTerminal({ title, icon, logs, color }: { title: string, icon: React.ReactNode, logs: string[], color: 'red' | 'blue' }) {
    const scrollRef = useRef<HTMLDivElement>(null);

    // Auto-scroll effect
    useEffect(() => {
        if (scrollRef.current) {
            scrollRef.current.scrollTop = scrollRef.current.scrollHeight;
        }
    }, [logs]); // Scroll whenever logs update

    const borderColor = color === 'red' ? 'border-red-500/30' : 'border-blue-500/30';
    const glowColor = color === 'red' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(59, 130, 246, 0.1)';
    const textColor = color === 'red' ? 'text-red-400' : 'text-blue-400';

    return (
        <div
            className={`bg-black/90 rounded-lg p-4 border ${borderColor} backdrop-blur-sm h-[500px] flex flex-col`}
            style={{ boxShadow: `0 0 15px ${glowColor}` }}
        >
            <div className="flex items-center justify-center relative gap-2 mb-3 border-b border-gray-800 pb-2">
                <div className="absolute left-0">{icon}</div>
                <h3 className={`text-xs font-bold tracking-widest ${textColor} text-center`}>{title}</h3>
            </div>
            <div
                ref={scrollRef}
                className="flex-1 overflow-y-auto font-mono text-xs space-y-1 pr-2 scrollbar-thin scrollbar-thumb-gray-800 scrollbar-track-transparent"
            >
                {logs.map((log, i) => (
                    <motion.div
                        key={i}
                        initial={{ opacity: 0, x: -10 }}
                        animate={{ opacity: 1, x: 0 }}
                        transition={{ delay: 0.1, duration: 0.3 }}
                        className={log.startsWith('>') ? 'text-gray-300' : 'text-gray-500'}
                    >
                        {log}
                    </motion.div>
                ))}
                <motion.div
                    animate={{ opacity: [0, 1, 0] }}
                    transition={{ repeat: Infinity, duration: 0.8 }}
                    className={`w-2 h-4 ${color === 'red' ? 'bg-red-500' : 'bg-blue-500'} mt-1`}
                />
            </div>
        </div>
    );
}

// Sub-component for Code Diff
function CodeDiffView({ diffData }: { diffData: any }) {
    // Default / Placeholder State
    const defaultVuln = {
        file: "src/login.py",
        vuln_code: 'query = "SELECT * FROM users WHERE user=\'" + u + "\'"\ncursor.execute(query)',
        secure_code: 'query = "SELECT * FROM users WHERE user=?"\ncursor.execute(query, (user,))',
        vuln_line: 1,
        secure_line: 1
    };

    const data = diffData || defaultVuln;

    return (
        <div
            className="bg-black/90 rounded-lg p-4 border border-purple-500/30 backdrop-blur-sm h-[500px] flex flex-col"
            style={{ boxShadow: '0 0 15px rgba(168, 85, 247, 0.1)' }}
        >
            <div className="flex items-center justify-center relative gap-2 mb-3 border-b border-gray-800 pb-2">
                <div className="absolute left-0"><FileDiff className="w-4 h-4 text-purple-400" /></div>
                <h3 className="text-xs font-bold tracking-widest text-purple-400 text-center">AUTOMATED PATCH VERIFICATION</h3>
            </div>

            <div className="flex-1 overflow-hidden grid grid-cols-2 gap-px bg-gray-800 border border-gray-800 rounded">
                {/* Vulnerable Side */}
                <div className="bg-[#1e1e1e] p-3 text-[10px] font-mono overflow-hidden relative group">
                    <div className="absolute top-2 right-2 bg-red-900/50 text-red-200 px-1.5 py-0.5 rounded text-[9px] flex items-center gap-1 border border-red-500/30">
                        <Unlock className="w-2 h-2" /> VULNERABLE
                    </div>
                    <div className="text-gray-500 mb-2">// {data.file}</div>

                    <pre className="text-gray-300 whitespace-pre-wrap font-mono">
                        {data.vuln_code}
                    </pre>
                </div>

                {/* Secured Side */}
                <div className="bg-[#1e1e1e] p-3 text-[10px] font-mono overflow-hidden relative group">
                    <div className="absolute top-2 right-2 bg-green-900/50 text-green-200 px-1.5 py-0.5 rounded text-[9px] flex items-center gap-1 border border-green-500/30">
                        <Lock className="w-2 h-2" /> SECURED
                    </div>
                    <div className="text-gray-500 mb-2">// {data.file}</div>

                    <pre className="text-gray-300 whitespace-pre-wrap font-mono">
                        {data.secure_code}
                    </pre>
                </div>
            </div>
        </div>
    );
}

// Sub-component for Blockchain Ledger
function BlockchainLedger({ data }: { data: typeof LEDGER_DATA }) {
    return (
        <div
            className="bg-black/90 rounded-lg p-4 border border-green-500/30 backdrop-blur-sm h-[500px] flex flex-col"
            style={{ boxShadow: '0 0 15px rgba(34, 197, 94, 0.1)' }}
        >
            <div className="flex items-center justify-center relative gap-2 mb-3 border-b border-gray-800 pb-2">
                <div className="absolute left-0"><LinkIcon className="w-4 h-4 text-green-400" /></div>
                <h3 className="text-xs font-bold tracking-widest text-green-400 text-center">WEILCHAIN IMMUTABLE LEDGER</h3>
            </div>

            <div className="flex-1 overflow-hidden">
                <table className="w-full text-left border-collapse">
                    <thead>
                        <tr className="text-[10px] text-gray-500 border-b border-gray-800">
                            <th className="pb-2 pl-2 font-mono">TIMESTAMP</th>
                            <th className="pb-2 font-mono">ACTION</th>
                            <th className="pb-2 font-mono">GAS COST</th>
                            <th className="pb-2 font-mono">TX HASH</th>
                        </tr>
                    </thead>
                    <tbody className="text-[11px] font-mono">
                        {data.map((row, i) => (
                            <tr
                                key={i}
                                className="border-b border-gray-900/50 text-gray-300 hover:bg-white/5 transition-colors"
                            >
                                <td className="py-2 pl-2 text-gray-500">{row.time}</td>
                                <td className="py-2">
                                    <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${row.action === 'VULN_DETECT' ? 'bg-red-900/30 text-red-400 border border-red-900/50' :
                                        row.action === 'PATCH_MINT' ? 'bg-purple-900/30 text-purple-400 border border-purple-900/50' :
                                            'bg-blue-900/30 text-blue-400 border border-blue-900/50'
                                        }`}>
                                        {row.action}
                                    </span>
                                </td>
                                <td className="py-2 text-gray-400">{row.gas}</td>
                                <td className="py-2 text-gray-600 font-mono text-[10px]">{row.tx}</td>
                            </tr>
                        ))}
                    </tbody>
                </table>
            </div>

            <div className="mt-auto pt-3 border-t border-gray-800 flex items-center justify-between text-[10px] text-gray-500">
                <div className="flex items-center gap-2">
                    <span className="relative flex h-2 w-2">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-green-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-2 w-2 bg-green-500"></span>
                    </span>
                    <span className="tracking-wider text-green-500/80 font-bold">LIVE MAINNET CONNECTION</span>
                </div>
                <div>
                    BLOCK HEIGHT: <span className="text-gray-300">19,204,832</span>
                </div>
            </div>
        </div>
    );
}
