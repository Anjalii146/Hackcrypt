'use client';

export default function BlockchainExplorer({ events }: { events: any[] }) {
    return (
        <div className="bg-gray-900 rounded-lg border border-purple-500/30 overflow-hidden shadow-xl">
            <div className="bg-purple-900/20 px-4 py-2 border-b border-purple-500/30">
                <h3 className="font-mono text-purple-400 font-bold">⛓️ BLOCKCHAIN AUDIT TRAIL</h3>
            </div>
            <div className="overflow-x-auto h-64 overflow-y-auto">
                <table className="w-full text-sm">
                    <thead className="bg-gray-800 sticky top-0">
                        <tr>
                            <th className="px-4 py-2 text-left text-gray-400">Timestamp</th>
                            <th className="px-4 py-2 text-left text-gray-400">Agent</th>
                            <th className="px-4 py-2 text-left text-gray-400">TX Hash</th>
                            <th className="px-4 py-2 text-left text-gray-400">Block</th>
                        </tr>
                    </thead>
                    <tbody>
                        {events.length === 0 ? (
                            <tr>
                                <td colSpan={4} className="px-4 py-8 text-center text-gray-500">
                                    ⏳ No events logged yet
                                </td>
                            </tr>
                        ) : (
                            events.map((event, idx) => (
                                <tr key={idx} className="border-t border-gray-800 hover:bg-gray-800/50">
                                    <td className="px-4 py-2 text-gray-300">
                                        {new Date(event.timestamp).toLocaleTimeString()}
                                    </td>
                                    <td className="px-4 py-2">
                                        <span className={`px-2 py-1 rounded text-xs font-bold ${event.agent === 'RED' ? 'bg-red-900/50 text-red-300' : 'bg-blue-900/50 text-blue-300'
                                            }`}>
                                            {event.agent}
                                        </span>
                                    </td>
                                    <td className="px-4 py-2 font-mono text-purple-400 flex items-center gap-2">
                                        {event.txHash?.slice(0, 10)}...
                                        {event.mock && <span className="text-xs text-yellow-500">(mock)</span>}
                                    </td>
                                    <td className="px-4 py-2 text-gray-300">#{event.block}</td>
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>
        </div>
    );
}
