// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title OuroborosLog
 * @dev Immutable audit trail for autonomous security events
 */
contract OuroborosLog {
    struct Incident {
        string agentType;      // "RED" or "BLUE"
        string action;         // "ATTACK_FOUND", "PATCH_APPLIED", etc.
        string dataHash;       // SHA-256 of the vulnerability report or patch
        uint256 timestamp;
        address reporter;
    }
    
    Incident[] public history;
    
    event ActionVerified(
        uint256 indexed incidentId,
        string agentType,
        string action,
        string dataHash,
        uint256 timestamp,
        address reporter
    );
    
    event CycleCompleted(uint256 indexed cycleNumber, uint256 attackId, uint256 patchId);
    
    /**
     * @dev Log a new security event to the blockchain
     */
    function logEvent(
        string memory _agentType,
        string memory _action,
        string memory _dataHash
    ) public returns (uint256) {
        uint256 incidentId = history.length;
        
        history.push(Incident({
            agentType: _agentType,
            action: _action,
            dataHash: _dataHash,
            timestamp: block.timestamp,
            reporter: msg.sender
        }));
        
        emit ActionVerified(
            incidentId,
            _agentType,
            _action,
            _dataHash,
            block.timestamp,
            msg.sender
        );
        
        return incidentId;
    }
    
    /**
     * @dev Get details of a specific incident
     */
    function getIncident(uint256 _id) public view returns (
        string memory agentType,
        string memory action,
        string memory dataHash,
        uint256 timestamp,
        address reporter
    ) {
        require(_id < history.length, "Incident does not exist");
        Incident memory incident = history[_id];
        return (
            incident.agentType,
            incident.action,
            incident.dataHash,
            incident.timestamp,
            incident.reporter
        );
    }
    
    /**
     * @dev Get total number of incidents logged
     */
    function getHistoryLength() public view returns (uint256) {
        return history.length;
    }
    
    /**
     * @dev Get the most recent incidents
     */
    function getRecentIncidents(uint256 _count) public view returns (Incident[] memory) {
        uint256 length = history.length;
        uint256 count = _count > length ? length : _count;
        
        Incident[] memory recent = new Incident[](count);
        for (uint256 i = 0; i < count; i++) {
            recent[i] = history[length - count + i];
        }
        
        return recent;
    }
}
