'use client';

import { useState } from 'react';
import { Target, Zap } from 'lucide-react';
import { motion } from 'framer-motion';

interface ScanInputPanelProps {
    onScanStart?: () => void;
}

export default function ScanInputPanel({ onScanStart }: ScanInputPanelProps) {
    const [targetUrl, setTargetUrl] = useState('');
    const [scanMode, setScanMode] = useState<'quick' | 'deep' | 'full'>('quick');
    const [isScanning, setIsScanning] = useState(false);
    const [error, setError] = useState('');

    const validateUrl = (url: string): boolean => {
        if (!url.trim()) {
            setError('Please enter a target URL');
            return false;
        }

        // Basic URL validation
        try {
            // Add protocol if missing
            const urlToValidate = url.startsWith('http') ? url : `https://${url}`;
            new URL(urlToValidate);
            setError('');
            return true;
        } catch (e) {
            setError('Invalid URL format');
            return false;
        }
    };

    const startScan = async () => {
        if (!validateUrl(targetUrl)) return;

        setIsScanning(true);
        setError('');

        try {
            // Add protocol if missing
            const urlToScan = targetUrl.startsWith('http') ? targetUrl : `https://${targetUrl}`;

            const response = await fetch('http://localhost:8000/start_simulation', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({
                    target_url: urlToScan,
                    mode: scanMode
                })
            });

            if (response.ok) {
                const data = await response.json();
                console.log('Scan started:', data);
                if (onScanStart) onScanStart();
            } else {
                const errorData = await response.json();
                setError(errorData.detail || 'Failed to start scan');
            }
        } catch (error) {
            console.error('Failed to start scan:', error);
            setError('Connection error. Is the backend running?');
        } finally {
            setIsScanning(false);
        }
    };

    const handleKeyPress = (e: React.KeyboardEvent) => {
        if (e.key === 'Enter' && !isScanning) {
            startScan();
        }
    };

    // Quick preset URLs for demo
    const presetUrls = [
        { label: 'E-commerce', url: 'shop.example.com', icon: '🛒' },
        { label: 'Banking', url: 'bank.example.com', icon: '🏦' },
        { label: 'Admin Panel', url: 'admin.example.com', icon: '⚙️' },
        { label: 'API', url: 'api.example.com/v1', icon: '🔌' },
    ];

    return (
        <div
            className="bg-black/90 rounded-lg p-6 border border-cyan-500/30 backdrop-blur-sm mb-6"
            style={{ boxShadow: '0 0 15px rgba(6, 182, 212, 0.1)' }}
        >
            <div className="flex items-center gap-2 mb-4">
                <Target className="w-5 h-5 text-cyan-400" />
                <h2 className="text-lg font-bold text-cyan-400 tracking-wider">TARGET SCANNER</h2>
            </div>

            {/* URL Input */}
            <div className="flex gap-3 mb-4">
                <input
                    type="text"
                    placeholder="Enter target URL (e.g., shop.example.com)"
                    value={targetUrl}
                    onChange={(e) => setTargetUrl(e.target.value)}
                    onKeyPress={handleKeyPress}
                    disabled={isScanning}
                    className="flex-1 bg-gray-900/50 border border-gray-700 rounded px-4 py-3 text-white font-mono text-sm focus:outline-none focus:border-cyan-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                />

                {/* Scan Mode Selector */}
                <select
                    value={scanMode}
                    onChange={(e) => setScanMode(e.target.value as any)}
                    disabled={isScanning}
                    className="bg-gray-900/50 border border-gray-700 rounded px-4 py-3 text-white font-mono text-sm focus:outline-none focus:border-cyan-500 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                >
                    <option value="quick">⚡ Quick</option>
                    <option value="deep">🔍 Deep</option>
                    <option value="full">🎯 Full</option>
                </select>

                {/* Start Scan Button */}
                <motion.button
                    whileHover={{ scale: isScanning ? 1 : 1.05 }}
                    whileTap={{ scale: isScanning ? 1 : 0.95 }}
                    onClick={startScan}
                    disabled={isScanning || !targetUrl.trim()}
                    className={`px-8 py-3 border-2 font-bold rounded-lg transition-all flex items-center gap-2 ${isScanning || !targetUrl.trim()
                            ? 'bg-gray-700/20 border-gray-600 text-gray-500 cursor-not-allowed'
                            : 'bg-red-600/20 border-red-500 text-red-400 hover:bg-red-600/30'
                        }`}
                    style={{
                        boxShadow: isScanning || !targetUrl.trim()
                            ? 'none'
                            : '0 0 15px rgba(239, 68, 68, 0.3)'
                    }}
                >
                    {isScanning ? (
                        <>
                            <div className="animate-spin h-4 w-4 border-2 border-gray-500 border-t-transparent rounded-full"></div>
                            SCANNING...
                        </>
                    ) : (
                        <>
                            <Zap className="w-4 h-4" />
                            START SCAN
                        </>
                    )}
                </motion.button>
            </div>

            {/* Error Message */}
            {error && (
                <motion.div
                    initial={{ opacity: 0, y: -10 }}
                    animate={{ opacity: 1, y: 0 }}
                    className="text-red-400 text-sm font-mono mb-3 bg-red-900/20 border border-red-500/30 rounded px-3 py-2"
                >
                    ⚠️ {error}
                </motion.div>
            )}

            {/* Quick Presets */}
            <div className="flex items-center gap-2 flex-wrap">
                <span className="text-xs text-gray-500 font-mono">Quick presets:</span>
                {presetUrls.map((preset) => (
                    <button
                        key={preset.url}
                        onClick={() => setTargetUrl(preset.url)}
                        disabled={isScanning}
                        className="text-xs font-mono text-cyan-400 hover:text-cyan-300 bg-cyan-900/20 hover:bg-cyan-900/30 border border-cyan-500/30 rounded px-2 py-1 transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
                    >
                        {preset.icon} {preset.label}
                    </button>
                ))}
            </div>
        </div>
    );
}
