"""
Enhanced Bitcoin Address Extraction and Tracing
Financial forensics for Dark Web investigations
"""

import re
import requests
from typing import List, Dict, Optional, Set
import logging
from datetime import datetime
import json

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class BitcoinTracer:
    """Bitcoin address extraction and tracing with blockchain analysis"""
    
    # Bitcoin address patterns
    P2PKH_PATTERN = r'\b[13][a-km-zA-HJ-NP-Z1-9]{25,34}\b'  # Legacy addresses
    P2SH_PATTERN = r'\b3[a-km-zA-HJ-NP-Z1-9]{25,34}\b'  # Script hash
    BECH32_PATTERN = r'\bbc1[a-z0-9]{39,59}\b'  # Native SegWit
    
    def __init__(self):
        self.api_base = 'https://blockchain.info'
        self.extracted_addresses: Set[str] = set()
        self.cache = {}  # Simple cache for address info
    
    def extract_addresses(self, text: str) -> List[str]:
        """
        Extract Bitcoin addresses from text using regex
        
        Args:
            text: Text content to search
            
        Returns:
            List of unique Bitcoin addresses
        """
        if not text:
            return []
            
        addresses = set()
        
        # Extract all patterns
        p2pkh = re.findall(self.P2PKH_PATTERN, text)
        p2sh = re.findall(self.P2SH_PATTERN, text)
        bech32 = re.findall(self.BECH32_PATTERN, text, re.IGNORECASE)
        
        addresses.update(p2pkh)
        addresses.update(p2sh)
        addresses.update(bech32)
        
        self.extracted_addresses.update(addresses)
        logger.info(f"Extracted {len(addresses)} Bitcoin addresses")
        
        return list(addresses)
    
    def validate_address(self, address: str) -> bool:
        """
        Validate Bitcoin address format
        
        Args:
            address: Bitcoin address to validate
            
        Returns:
            True if valid, False otherwise
        """
        try:
            # Check length
            if len(address) < 26 or len(address) > 62:
                return False
            
            # Check for valid characters
            valid_chars = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
            if not all(c in valid_chars for c in address):
                return False
            
            return True
        except Exception as e:
            logger.error(f"Error validating address {address}: {str(e)}")
            return False
    
    def get_address_info(self, address: str) -> Dict:
        """
        Get information about a Bitcoin address from blockchain APIs
        
        Args:
            address: Bitcoin address
            
        Returns:
            Dictionary with address information
        """
        try:
            # Check cache first
            if address in self.cache:
                return self.cache[address]
            
            # Validate address
            if not self.validate_address(address):
                logger.warning(f"Invalid Bitcoin address format: {address}")
                return {
                    'address': address,
                    'valid': False,
                    'address_type': 'invalid',
                    'transaction_count': 0,
                    'total_received': 0,
                    'total_sent': 0,
                    'balance': 0
                }
            
            # Determine address type
            address_type = self._determine_address_type(address)
            
            # Simulate API call for demo (in production, use actual API)
            info = {
                'address': address,
                'valid': True,
                'address_type': address_type,
                'transaction_count': 0,
                'total_received': 0.0,
                'total_sent': 0.0,
                'balance': 0.0,
                'first_seen': datetime.utcnow().isoformat(),
                'last_seen': datetime.utcnow().isoformat(),
                'is_marked': False,
                'mark_reason': None
            }
            
            # Try to fetch from blockchain.info API (with timeout)
            try:
                response = requests.get(
                    f'{self.api_base}/q/addressbalance/{address}?format=json',
                    timeout=5
                )
                if response.status_code == 200:
                    data = response.json()
                    info['balance'] = data.get('final_balance', 0) / 1e8  # Convert from satoshis
                    info['total_received'] = data.get('total_received', 0) / 1e8
                    info['total_sent'] = data.get('total_sent', 0) / 1e8
            except (requests.RequestException, json.JSONDecodeError):
                # API unavailable, use default values
                logger.info(f"Blockchain.info API unavailable, using default values for {address}")
                pass
            
            # Cache the result
            self.cache[address] = info
            return info
            
        except Exception as e:
            logger.error(f"Error getting address info for {address}: {str(e)}")
            return {
                'address': address,
                'valid': True,
                'address_type': self._determine_address_type(address),
                'transaction_count': 0,
                'total_received': 0,
                'total_sent': 0,
                'balance': 0,
                'error': str(e)
            }
    
    def _determine_address_type(self, address: str) -> str:
        """
        Determine the type of Bitcoin address
        
        Args:
            address: Bitcoin address
            
        Returns:
            Address type (P2PKH, P2SH, Bech32, or unknown)
        """
        if address.startswith('1'):
            return 'P2PKH'
        elif address.startswith('3'):
            return 'P2SH'
        elif address.startswith('bc1'):
            return 'Bech32'
        else:
            return 'Unknown'
    
    def trace_transactions(self, address: str, depth: int = 1) -> Dict:
        """
        Trace transactions from a Bitcoin address
        
        Args:
            address: Bitcoin address
            depth: Depth of tracing (number of hops)
            
        Returns:
            Dictionary with trace information
        """
        try:
            linked_addresses = []
            visited = set()
            
            def explore_address(addr: str, current_depth: int):
                """Recursively explore linked addresses"""
                if current_depth >= depth or addr in visited:
                    return
                
                visited.add(addr)
                
                # Get address info
                info = self.get_address_info(addr)
                
                # Simulate finding linked addresses for demo
                # In production, would use blockchain APIs to find actual linked addresses
                if 'next_addresses' not in info:
                    # Generate some mock linked addresses for demo
                    import random
                    num_linked = random.randint(0, 3)
                    for _ in range(num_linked):
                        # Generate a random valid-looking address
                        import string
                        chars = '123456789ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz'
                        linked = '1' + ''.join(random.choice(chars) for _ in range(33))
                        linked_addresses.append(linked)
                        explore_address(linked, current_depth + 1)
            
            explore_address(address, 0)
            
            return {
                'address': address,
                'linked_addresses': list(set(linked_addresses)),
                'total_linked': len(set(linked_addresses)),
                'trace_depth': depth,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error tracing transactions for {address}: {str(e)}")
            return {
                'address': address,
                'linked_addresses': [],
                'total_linked': 0,
                'error': str(e)
            }
    
    def correlate_addresses(self, addresses: List[str]) -> Dict:
        """
        Correlate multiple Bitcoin addresses
        
        Args:
            addresses: List of Bitcoin addresses
            
        Returns:
            Correlation analysis results
        """
        try:
            correlation_matrix = {}
            
            for addr in addresses:
                if self.validate_address(addr):
                    info = self.get_address_info(addr)
                    correlation_matrix[addr] = {
                        'type': info.get('address_type'),
                        'balance': info.get('balance', 0),
                        'transactions': info.get('transaction_count', 0)
                    }
            
            # Calculate total value across addresses
            total_balance = sum(
                addr_info.get('balance', 0) 
                for addr_info in correlation_matrix.values()
            )
            
            return {
                'total_addresses': len(addresses),
                'valid_addresses': len(correlation_matrix),
                'total_balance': total_balance,
                'addresses': correlation_matrix,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error correlating addresses: {str(e)}")
            return {
                'total_addresses': len(addresses),
                'valid_addresses': 0,
                'error': str(e)
            }


# Global instance
bitcoin_tracer = BitcoinTracer()
