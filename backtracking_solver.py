import random
import itertools
from typing import List, Dict, Tuple, Set
from config import SYNONYMS_DICT, get_synonyms, get_all_forbidden_words

class BacktrackingSolver:
    
    def __init__(self, max_solutions: int = 15, max_depth: int = 100):
        self.max_solutions = max_solutions
        self.max_depth = max_depth
        self.solutions_found = 0
        self.search_space_size = 0
        self.pruned_branches = 0

        self.synonyms_dict = SYNONYMS_DICT
        

        self.neutral_words = [
            "orang", "individu", "seseorang", "pihak", "oknum", 
            "figur", "subjek", "objek", "entitas", "elemen",
            "komponen", "unsur", "faktor", "variabel", "parameter"
        ]

        self.constructive_words = [
            "saya", "kita", "mari", "bisa", "mungkin", "solusi", 
            "baik", "positif", "membangun", "bantu", "dukung",
            "kerja sama", "kolaborasi", "sinergi", "harmoni", "damai"
        ]
        

        self.rephrase_templates = [
            "Saya merasa bahwa {}",
            "Menurut pendapat saya, {}",
            "Dari sudut pandang saya, {}",
            "Jika boleh saya katakan, {}",
            "Saya perhatikan bahwa {}",
            "Tampaknya {}",
            "Sepertinya {}",
            "Mungkin {}",
            "Kemungkinan {}",
            "Bisa jadi {}"
        ]
    
    def generate_alternatives(self, original_message: str, 
                              forbidden_words: List[str]) -> List[str]:
        self.solutions_found = 0
        self.search_space_size = 0
        self.pruned_branches = 0
        
        all_solutions = []
        

        backtracking_solutions = self._backtrack_substitution(
            original_message, forbidden_words
        )
        all_solutions.extend(backtracking_solutions)
        
        if len(all_solutions) < self.max_solutions:
            paraphrase_solutions = self._generate_paraphrases(
                original_message, forbidden_words
            )
            all_solutions.extend(paraphrase_solutions)

        if len(all_solutions) < self.max_solutions:
            restructuring_solutions = self._restructure_message(
                original_message, forbidden_words
            )
            all_solutions.extend(restructuring_solutions)

        if len(all_solutions) < self.max_solutions:
            generic_solutions = self._generate_generic_solutions(
                original_message, forbidden_words
            )
            all_solutions.extend(generic_solutions)
        
        unique_solutions = list(dict.fromkeys(all_solutions))
        

        if len(unique_solutions) < 10:
            standard_solutions = self._get_standard_solutions(
                original_message, forbidden_words
            )
            for sol in standard_solutions:
                if sol not in unique_solutions:
                    unique_solutions.append(sol)
        

        return unique_solutions[:self.max_solutions]
    
    def _backtrack_substitution(self, message: str, 
                                forbidden_words: List[str]) -> List[str]:
        
        solutions = []
        words = message.split()
        
     
        self._backtrack_recursive(
            words=words,
            index=0,
            current_solution=[],
            forbidden_words=forbidden_words,
            all_solutions=solutions,
            depth=0
        )
        
        return solutions
    
    def _backtrack_recursive(self, words: List[str], index: int, 
                             current_solution: List[str], 
                             forbidden_words: List[str], 
                             all_solutions: List[str],
                             depth: int) -> bool:
        if depth > self.max_depth:
            self.pruned_branches += 1
            return False
        
        if index >= len(words):
            solution_text = ' '.join(current_solution)
            
            if (self._is_valid_solution(solution_text, forbidden_words) and 
                solution_text not in all_solutions):
                
                all_solutions.append(solution_text)
                self.solutions_found += 1
                
                if self.solutions_found >= self.max_solutions:
                    return True
            
            return False
        
        current_word = words[index]
        self.search_space_size += 1
        
        is_forbidden = any(
            forbidden_word in current_word.lower() 
            for forbidden_word in forbidden_words
        )
        
        if is_forbidden:
            synonyms = self._get_word_synonyms(current_word, forbidden_words)
            

            for synonym in synonyms:
                if len(synonyms) > 5 and synonyms.index(synonym) >= 5:
                    self.pruned_branches += 1
                    break
                
                new_solution = current_solution + [synonym]
                
                if self._backtrack_recursive(
                    words, index + 1, new_solution, 
                    forbidden_words, all_solutions, depth + 1
                ):
                    return True
            

            new_solution = current_solution 
            if self._backtrack_recursive(
                words, index + 1, new_solution, 
                forbidden_words, all_solutions, depth + 1
            ):
                return True

            new_solution = current_solution + [current_word]
            
            if self._backtrack_recursive(
                words, index + 1, new_solution, 
                forbidden_words, all_solutions, depth + 1
            ):
                return True
        
        return False
    
    def _get_word_synonyms(self, word: str, 
                           forbidden_words: List[str]) -> List[str]:
        synonyms = []
        word_lower = word.lower()

        for forbidden_word in forbidden_words:
            if forbidden_word in word_lower:
                specific_synonyms = self.synonyms_dict.get(forbidden_word, [])
                synonyms.extend(specific_synonyms)
        
        if not synonyms:
            synonyms = get_synonyms(word_lower)
            
            if not synonyms:
                synonyms = self.neutral_words
        
        variations = self._generate_word_variations(word, synonyms)
        synonyms.extend(variations)
        

        unique_synonyms = list(dict.fromkeys(synonyms))
        
        return unique_synonyms
    
    def _generate_word_variations(self, original_word: str, 
                                  synonyms: List[str]) -> List[str]:
        variations = []
        prefixes = ["dasar ", "sangat ", "amat ", "terlalu ", "benar-benar "]
        for prefix in prefixes:
            if original_word.lower().startswith(prefix):
                for synonym in synonyms:
                    variations.append(prefix + synonym)
        

        suffixes = [" sekali", " banget", " amat", " sangat"]
        for suffix in suffixes:
            if original_word.lower().endswith(suffix):
                for synonym in synonyms:
                    variations.append(synonym + suffix)
        
        return variations
    
    def _is_valid_solution(self, solution: str, 
                           forbidden_words: List[str]) -> bool:
        solution_lower = solution.lower()
        

        if len(solution) < 3 or len(solution) > 500:
            return False
        

        for forbidden_word in forbidden_words:
            if forbidden_word in solution_lower:
                pattern = f" {forbidden_word} "
                if pattern in f" {solution_lower} ":
                    return False
        
        words = solution.split()
        if len(words) < 2:
            return False
        
        return True
    
    def _generate_paraphrases(self, message: str, 
                              forbidden_words: List[str]) -> List[str]:
        paraphrases = []
        
        clean_message = message
        for word in forbidden_words:
            clean_message = clean_message.replace(word, "")
        
        clean_message = ' '.join(clean_message.split())  
        

        for template in self.rephrase_templates:
            paraphrase = template.format(clean_message)
            if self._is_valid_solution(paraphrase, forbidden_words):
                paraphrases.append(paraphrase)
        
        return paraphrases[:5]
    
    def _restructure_message(self, message: str, 
                             forbidden_words: List[str]) -> List[str]:
        restructured = []
        
        sentences = message.split('.')
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            words = sentence.split()
            
            clean_words = [
                w for w in words 
                if not any(fw in w.lower() for fw in forbidden_words)
            ]
            
            if len(clean_words) >= 2:
                for _ in range(3):
                    random.shuffle(clean_words)
                    new_sentence = ' '.join(clean_words) + '.'
                    
                    if self._is_valid_solution(new_sentence, forbidden_words):
                        restructured.append(new_sentence)
        
        return restructured[:5]
    
    def _generate_generic_solutions(self, message: str, 
                                    forbidden_words: List[str]) -> List[str]:
        generic = []
        
        constructive_responses = [
            "Saya memahami maksud Anda, mari kita cari solusi bersama.",
            "Komunikasi yang baik adalah kunci pemahaman.",
            "Mari kita fokus pada penyelesaian masalah.",
            "Setiap pendapat berharga, terima kasih atas masukan Anda.",
            "Saya menghargai kejujuran Anda dalam berkomunikasi.",
            "Mari kita jaga percakapan tetap produktif.",
            "Terima kasih telah berbagi pemikiran Anda.",
            "Saya mendengarkan Anda dengan penuh perhatian.",
            "Mari kita lanjutkan diskusi dengan kepala dingin.",
            "Setiap masalah memiliki solusi, mari kita temukan bersama."
        ]
        
        generic.extend(constructive_responses)

        censored_message = message
        for word in forbidden_words:
            if len(word) > 2:
                censored = word[0] + '*' * (len(word) - 2) + word[-1]
                censored_message = censored_message.replace(word, censored)
        
        if censored_message != message:
            generic.append(censored_message)
        
        return generic[:5]
    
    def _get_standard_solutions(self, message: str, 
                                forbidden_words: List[str]) -> List[str]:
        standard = []
        
        standard_templates = [
            "Pesan telah dimodifikasi untuk menghilangkan kata tidak pantas: {}",
            "Versi yang lebih sopan: {}",
            "Dengan menghormati: {}",
            "Alternatif yang lebih baik: {}",
            "Saran penyampaian: {}",
            "Cara lain menyatakan: {}",
            "Ungkapan yang lebih tepat: {}",
            "Bahasa yang lebih santun: {}",
            "Komunikasi efektif: {}",
            "Penyampaian konstruktif: {}"
        ]

        clean_message = message
        for word in forbidden_words:
            clean_message = clean_message.replace(word, "")
        
        clean_message = ' '.join(clean_message.split())
        
        for template in standard_templates:
            solution = template.format(clean_message)
            if self._is_valid_solution(solution, forbidden_words):
                standard.append(solution)
        
        return standard
    
    def get_solutions_with_ratings(self, original_message: str, 
                                   forbidden_words: List[str]) -> List[Dict]:
        alternatives = self.generate_alternatives(original_message, forbidden_words)
        
        rated_solutions = []
        for i, solution in enumerate(alternatives, 1):
            rating = self._rate_solution(solution, original_message, forbidden_words)
            explanation = self._generate_explanation(solution, original_message)
            
            rated_solutions.append({
                "id": i,
                "solution": solution,
                "rating": rating,
                "explanation": explanation,
                "length_diff": abs(len(solution) - len(original_message))
            })
        rated_solutions.sort(key=lambda x: x["rating"], reverse=True)
        
        return rated_solutions[:10]
    
    def _rate_solution(self, solution: str, original_message: str, 
                       forbidden_words: List[str]) -> float:
      
        rating = 5.0  
        solution_lower = solution.lower()
        has_forbidden = False
        
        for word in forbidden_words:
            if word in solution_lower:
                has_forbidden = True
                break
        
        if not has_forbidden:
            rating += 3.0
        
        length_diff = abs(len(solution) - len(original_message))
        if length_diff < 10:
            rating += 2.0
        elif length_diff > 100:
            rating -= 1.0
        
        original_lower = original_message.lower()
        
        for word in forbidden_words:
            if word in original_lower and word not in solution_lower:
                rating += 0.5
        for word in self.constructive_words:
            if word in solution_lower:
                rating += 0.1

        rating += 2.0
        rating = max(0.0, min(10.0, rating))
        
        return round(rating, 1)
    
    def _generate_explanation(self, solution: str, 
                              original_message: str) -> str:
        explanations = [
            "Solusi ini mengganti kata-kata tidak pantas dengan sinonim yang lebih sopan.",
            "Pesan telah direstrukturisasi untuk menyampaikan maksud yang sama dengan cara yang lebih baik.",
            "Menggunakan pendekatan positif untuk menyampaikan kritik atau keluhan.",
            "Mempertahankan inti pesan sambil menghilangkan unsur yang tidak pantas.",
            "Solusi konstruktif yang fokus pada pemecahan masalah, bukan pada pelampiasan emosi.",
            "Menggunakan bahasa yang lebih formal dan profesional.",
            "Mengubah nada pesan dari negatif menjadi netral atau positif.",
            "Menghilangkan kata-kata yang bisa menimbulkan konflik.",
            "Memperbaiki pesan dengan tetap menjaga hubungan interpersonal.",
            "Memberikan alternatif komunikasi yang lebih efektif dan beretika."
        ]
        length_diff = abs(len(solution) - len(original_message))
        
        if length_diff < 5:
            return explanations[0] 
        elif length_diff < 20:
            return explanations[1]  
        else:
            return explanations[2]  
    
    def get_stats(self) -> Dict:
        return {
            "max_solutions": self.max_solutions,
            "max_depth": self.max_depth,
            "search_space_size": self.search_space_size,
            "pruned_branches": self.pruned_branches,
            "pruning_rate": self.pruned_branches / max(self.search_space_size, 1)
        }