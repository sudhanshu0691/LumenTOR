"""
Bitcoin Address Extraction and Basic Tracing
Financial forensics for Dark Web investigations
"""

import re
import requests
from typing import List, Dict, Optional, Set
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BitcoinTracer:
    """Bitcoin address extraction and basic tracing"""
    
    # Bitcoin address patterns
    P2PKH_PATTERN = r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'  # Legacy addresses
    P2SH_PATTERN = r'\b3[a-km-zA-HJ-NP-Z1-9]{25,34}\b'  # Script hash
    BECH32_PATTERN = r'\bbc1[a-z0-9]{39,59}\b'  # Native SegWit
    
    def __init__(self):
        self.api_base = 'https://blockchain.info'
        self.extracted_addresses: Set[str] = set()
    
    def extract_addresses(self, text: str) -> List[str]:
        """
        Extract Bitcoin addresses from text using regex
        
        Args:
            text: Text content to search
            
        Returns:
            List of unique Bitcoin addresses
        """
        addresses = set()
        
        # Extract all patterns
        p2pkh = re.findall(self.P2PKH_PATTERN, text)
        p2sh = re.findall(self.P2SH_PATTERN, text)
        bech32 = re.findall(self.BECH32_PATTERN, text, re.IGNORECASE)
        
        addresses.update(p2pkh)
        addresses.update(p2sh)
        addresses.update(bech32)
        
        # Validate addresses (basic checks)
        validated = []
        for addr in addresses:
            if self._is_valid_address(addr):
                validated.append(addr)
                self.extracted_addresses.add(addr)
        
        return validated
    
    def _is_valid_address(self, address: str) -> bool:
        """Basic Bitcoin address validation"""
        # Check length
        if len(address) < 26 or len(address) > 62:
            return False
        
        # Check character set (Base58 for legacy, bech32 for native)
        if address.startswith('bc1'):
            return bool(re.match(r'^bc1[a-z0-9]{39,59}$', address.lower()))
        else:
            return bool(re.match(r'^[13][a-km-zA-HJ-NP-Z1-9]{25,34}$', address))
    
    def _get_address_type(self, address: str) -> str:
        """Determine Bitcoin address type"""
        if address.startswith('1'):
            return 'P2PKH'
        elif address.startswith('3'):
            return 'P2SH'
        elif address.startswith('bc1'):
            return 'Bech32'
        else:
            return 'unknown'
    
    def get_address_info(self, address: str) -> Optional[Dict]:
        """
        Get Bitcoin address information from blockchain API
        
        Args:
            address: Bitcoin address
            
        Returns:
            Dictionary with address information or None if failed
        """
        try:
            url = f'{self.api_base}/rawaddr/{address}'
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    'address': address,
                    'address_type': self._get_address_type(address),
                    'transaction_count': data.get('n_tx', 0),
                    'total_received': data.get('total_received', 0) / 100000000,  # Convert satoshi to BTC
                    'total_sent': data.get('total_sent', 0) / 100000000,
                    'balance': data.get('final_balance', 0) / 100000000,
                    'first_seen': datetime.fromtimestamp(data.get('first_seen', 0)).isoformat() if data.get('first_seen') else None,
                    'raw_data': data
                }
            else:
                logger.warning(f"Failed to fetch info for address {address}: HTTP {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Error fetching address info for {address}: {str(e)}")
            return None
    
    def trace_transactions(self, address: str, depth: int = 1) -> Dict:
        """
        Basic transaction tracing (limited depth)
        
        Args:
            address: Starting Bitcoin address
            depth: Tracing depth (1 = direct connections only)
            
        Returns:
            Dictionary with traced addresses and transactions
        """
        traced = {
            'source_address': address,
            'linked_addresses': [],
            'transactions': [],
            'depth': depth
        }
        
        try:
            # Get address info
            info = self.get_address_info(address)
            if not info:
                return traced
            
            # Get recent transactions
            url = f'{self.api_base}/rawaddr/{address}'
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                transactions = data.get('txs', [])[:10]  # Limit to 10 recent transactions
                
                linked_addresses = set()
                
                for tx in transactions:
                    tx_info = {
                        'hash': tx.get('hash'),
                        'time': datetime.fromtimestamp(tx.get('time', 0)).isoformat() if tx.get('time') else None,
                        'inputs': [],
                        'outputs': []
                    }
                    
                    # Extract input addresses
                    for inp in tx.get('inputs', []):
                        prev_out = inp.get('prev_out', {})
                        if 'addr' in prev_out:
                            linked_addresses.add(prev_out['addr'])
                            tx_info['inputs'].append(prev_out['addr'])
                    
                    # Extract output addresses
                    for out in tx.get('out', []):
                        if 'addr' in out:
                            linked_addresses.add(out['addr'])
                            tx_info['outputs'].append(out['addr'])
                    
                    traced['transactions'].append(tx_info)
                
                traced['linked_addresses'] = list(linked_addresses)
                
        except Exception as e:
            logger.error(f"Error tracing transactions for {address}: {str(e)}")
        
        return traced
    
    def analyze_financial_links(self, addresses: List[str]) -> Dict:
        """
        Analyze financial relationships between addresses
        
        Args:
            addresses: List of Bitcoin addresses
            
        Returns:
            Dictionary with financial link analysis
        """
        analysis = {
            'addresses': [],
            'total_volume': 0.0,
            'active_addresses': 0,
            'suspicious_patterns': []
        }
        
        for addr in addresses:
            info = self.get_address_info(addr)
            if info:
                analysis['addresses'].append(info)
                analysis['total_volume'] += info.get('total_received', 0)
                
                if info.get('transaction_count', 0) > 0:
                    analysis['active_addresses'] += 1
                
                # Detect suspicious patterns
                if info.get('transaction_count', 0) > 100:
                    analysis['suspicious_patterns'].append({
                        'address': addr,
                        'pattern': 'high_transaction_volume',
                        'transaction_count': info.get('transaction_count')
                    })
        
        return analysis

# Global instance
bitcoin_tracer = BitcoinTracer()
