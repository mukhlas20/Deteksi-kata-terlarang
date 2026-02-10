import time
from typing import List, Dict, Tuple

class KMPAlgorithm:
    
    @staticmethod
    def compute_lps(pattern: str) -> List[int]:
        if not pattern:
            return []
        
        lps = [0] * len(pattern)
        length = 0 
        i = 1
        
        while i < len(pattern):
            if pattern[i] == pattern[length]:
                length += 1
                lps[i] = length
                i += 1
            else:
                if length != 0:                  
                    length = lps[length - 1]
                else:         
                    lps[i] = 0
                    i += 1
        
        return lps
    
    @staticmethod
    def search(text: str, pattern: str, case_sensitive: bool = False) -> List[int]:
     
        if not pattern:
            return []
        
        
        if not case_sensitive:
            text_lower = text.lower()
            pattern_lower = pattern.lower()
        else:
            text_lower = text
            pattern_lower = pattern
        
        
        lps = KMPAlgorithm.compute_lps(pattern_lower)
        positions = []
        
        i = 0  
        j = 0  
        
        while i < len(text_lower):
            if pattern_lower[j] == text_lower[i]:
                i += 1
                j += 1
            
            if j == len(pattern_lower):
                positions.append(i - j)
                j = lps[j - 1]  
            elif i < len(text_lower) and pattern_lower[j] != text_lower[i]:
                # Tidak cocok
                if j != 0:
                    j = lps[j - 1]  
                else:
                    i += 1
        
        return positions
    
    @staticmethod
    def search_multiple_patterns(text: str, patterns: List[str], 
                                 case_sensitive: bool = False) -> Dict[str, List[int]]:
        results = {}
        
        for pattern in patterns:
            positions = KMPAlgorithm.search(text, pattern, case_sensitive)
            if positions:
                results[pattern] = positions
        
        return results
    
    @staticmethod
    def search_with_stats(text: str, pattern: str, 
                          case_sensitive: bool = False) -> Dict:
        start_time = time.time()
        positions = KMPAlgorithm.search(text, pattern, case_sensitive)
        end_time = time.time()
        
        search_time = (end_time - start_time) * 1000  # dalam milidetik
        
        return {
            "pattern": pattern,
            "text_length": len(text),
            "pattern_length": len(pattern),
            "occurrences": len(positions),
            "positions": positions,
            "search_time_ms": search_time,
            "algorithm": "KMP"
        }
    
    @staticmethod
    def search_all_variations(text: str, patterns: List[str], 
                              case_sensitive: bool = False) -> Dict[str, Dict]:
        results = {}
        
        for pattern in patterns:
            result = KMPAlgorithm.search_with_stats(text, pattern, case_sensitive)
            results[pattern] = result
        
        return results
    
    @staticmethod
    def find_pattern_boundaries(text: str, pattern: str, 
                                case_sensitive: bool = False) -> List[Tuple[int, int]]:
        positions = KMPAlgorithm.search(text, pattern, case_sensitive)
        boundaries = [(pos, pos + len(pattern)) for pos in positions]
        return boundaries
    
    @staticmethod
    def highlight_pattern_in_text(text: str, pattern: str, 
                                  case_sensitive: bool = False) -> str:
        boundaries = KMPAlgorithm.find_pattern_boundaries(text, pattern, case_sensitive)
        
        
        boundaries.sort(reverse=True)
        
        highlighted = text
        for start, end in boundaries:
            highlighted = highlighted[:start] + "[" + highlighted[start:end] + "]" + highlighted[end:]
        
        return highlighted
    
    @staticmethod
    def compare_with_naive_search(text: str, pattern: str, 
                                  case_sensitive: bool = False) -> Dict:
       
        kmp_start = time.time()
        kmp_positions = KMPAlgorithm.search(text, pattern, case_sensitive)
        kmp_end = time.time()
        kmp_time = (kmp_end - kmp_start) * 1000
        
        
        if not case_sensitive:
            text_search = text.lower()
            pattern_search = pattern.lower()
        else:
            text_search = text
            pattern_search = pattern
        
        naive_start = time.time()
        naive_positions = []
        n = len(text_search)
        m = len(pattern_search)
        
        for i in range(n - m + 1):
            j = 0
            while j < m and text_search[i + j] == pattern_search[j]:
                j += 1
            
            if j == m:
                naive_positions.append(i)
        
        naive_end = time.time()
        naive_time = (naive_end - naive_start) * 1000
        
        return {
            "pattern": pattern,
            "text_length": n,
            "pattern_length": m,
            "kmp": {
                "occurrences": len(kmp_positions),
                "positions": kmp_positions,
                "time_ms": kmp_time
            },
            "naive": {
                "occurrences": len(naive_positions),
                "positions": naive_positions,
                "time_ms": naive_time
            },
            "improvement": naive_time / kmp_time if kmp_time > 0 else float('inf')
        }
    
    @staticmethod
    def visualize_search_process(text: str, pattern: str, 
                                 case_sensitive: bool = False) -> List[str]:
        if not case_sensitive:
            text_lower = text.lower()
            pattern_lower = pattern.lower()
        else:
            text_lower = text
            pattern_lower = pattern
        
        lps = KMPAlgorithm.compute_lps(pattern_lower)
        
        steps = []
        steps.append("=== VISUALISASI ALGORITMA KMP ===")
        steps.append(f"Teks: '{text}'")
        steps.append(f"Pola: '{pattern}'")
        steps.append(f"Panjang teks: {len(text)}")
        steps.append(f"Panjang pola: {len(pattern)}")
        steps.append("")
        
        steps.append("1. TABEL LPS:")
        steps.append(f"   Pola: {' '.join(pattern_lower)}")
        steps.append(f"   LPS : {' '.join(str(x) for x in lps)}")
        steps.append("")
        
        steps.append("2. PROSES PENCARIAN:")
        
        i = 0  
        j = 0  
        step_num = 0
        
        while i < len(text_lower):
            step_num += 1
            
           
            steps.append(f"   Langkah {step_num}:")
            steps.append(f"   i={i}, j={j}")
            
           
            spaces = " " * (i - j)
            steps.append(f"   Teks:    {text_lower}")
            steps.append(f"   Pola:    {spaces}{pattern_lower}")
            
            if j < len(pattern_lower):
                marker = spaces + " " * j + "^"
                steps.append(f"           {marker}")
            
            
            if pattern_lower[j] == text_lower[i]:
                steps.append(f"   Cocok: '{pattern_lower[j]}' == '{text_lower[i]}'")
                steps.append(f"   i={i}→{i+1}, j={j}→{j+1}")
                i += 1
                j += 1
            else:
                steps.append(f"   Tidak cocok: '{pattern_lower[j]}' != '{text_lower[i]}'")
                if j != 0:
                    steps.append(f"   j={j}→LPS[{j-1}]={lps[j-1]}")
                    j = lps[j - 1]
                else:
                    steps.append(f"   j=0, i={i}→{i+1}")
                    i += 1
            
            
            if j == len(pattern_lower):
                found_pos = i - j
                steps.append(f"   ★ POLA DITEMUKAN di indeks {found_pos} ★")
                j = lps[j - 1]
            
            steps.append("")
            
           
            if step_num >= 30:
                steps.append("   ... (visualisasi dibatasi 30 langkah)")
                break
        
       
        positions = KMPAlgorithm.search(text, pattern, case_sensitive)
        steps.append("3. HASIL AKHIR:")
        steps.append(f"   Pola ditemukan {len(positions)} kali")
        
        if positions:
            steps.append(f"   Posisi: {positions}")
        
        return steps