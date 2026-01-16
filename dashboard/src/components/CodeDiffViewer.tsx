'use client';

export default function CodeDiffViewer({ original, patched }: { original: string; patched: string }) {
    return (
        <div className="bg-gray-900 rounded-lg border border-purple-500/30 overflow-hidden shadow-xl">
            <div className="bg-purple-900/20 px-4 py-2 border-b border-purple-500/30">
                <h3 className="font-mono text-purple-400 font-bold">🔧 CODE PATCH COMPARISON</h3>
            </div>
            <div className="grid grid-cols-2 divide-x divide-gray-800 h-64">
                {/* Original Code */}
                <div className="overflow-auto">
                    <div className="bg-red-900/10 px-4 py-2 border-b border-gray-800">
                        <p className="text-xs text-red-400 font-mono">❌ Vulnerable Code</p>
                    </div>
                    <pre className="p-4 text-xs text-gray-300 terminal">
                        {original || '// Waiting for vulnerability detection...'}
                    </pre>
                </div>

                {/* Patched Code */}
                <div className="overflow-auto">
                    <div className="bg-green-900/10 px-4 py-2 border-b border-gray-800">
                        <p className="text-xs text-green-400 font-mono">✅ Patched Code</p>
                    </div>
                    <pre className="p-4 text-xs text-gray-300 terminal">
                        {patched || '// Awaiting patch generation...'}
                    </pre>
                </div>
            </div>
        </div>
    );
}
