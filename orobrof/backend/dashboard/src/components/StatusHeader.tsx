'use client';

export default function StatusHeader({ state, isConnected }: { state: string; isConnected: boolean }) {
    const stateConfig: Record<string, { color: string; emoji: string; message: string }> = {
        MONITORING: { color: 'bg-green-500', emoji: '🛡️', message: 'IMMUNE - System Monitoring' },
        UNDER_ATTACK: { color: 'bg-red-500', emoji: '🔴', message: 'COMPROMISED - Attack Detected' },
        ANALYZING: { color: 'bg-yellow-500', emoji: '🔍', message: 'ANALYZING - Threat Assessment' },
        PATCHING: { color: 'bg-yellow-500', emoji: '🔧', message: 'DEFENDING - Applying Patch' },
        VERIFYING: { color: 'bg-blue-500', emoji: '⛓️', message: 'VERIFYING - Blockchain Logging' },
        SECURED: { color: 'bg-green-500', emoji: '✅', message: 'SECURED - Threat Neutralized. Liability Insured.' }
    };

    const config = stateConfig[state] || stateConfig.MONITORING;

    return (
        <header className="bg-gray-900 border-b border-gray-800 p-6">
            <div className="container mx-auto flex items-center justify-between">
                <div className="flex items-center space-x-4">
                    <h1 className="text-3xl font-bold bg-gradient-to-r from-red-500 via-purple-500 to-blue-500 bg-clip-text text-transparent">
                        🐍 PROJECT OUROBOROS
                    </h1>
                    <div className={`h-3 w-3 rounded-full ${isConnected ? 'bg-green-500' : 'bg-gray-500'} animate-pulse`}></div>
                </div>

                <div className="flex items-center space-x-4">
                    <div className={`px-6 py-3 rounded-lg ${config.color} bg-opacity-20 border border-current`}>
                        <span className="text-2xl mr-2">{config.emoji}</span>
                        <span className="font-mono font-bold">{config.message}</span>
                    </div>
                </div>
            </div>
        </header>
    );
}
