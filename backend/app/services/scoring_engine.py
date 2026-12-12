from typing import List, Dict, Any, Optional

class ScoringEngine:
    @staticmethod
    def evaluate_nat(user_value: str, correct_value: str, positive_marks: float = 4.0, negative_marks: float = 0.0) -> Dict[str, Any]:
        """Evaluates Numerical Answer Type with float precision tolerance."""
        if not user_value or not user_value.strip():
            return {"is_correct": False, "marks": 0.0, "status": "UNATTEMPTED"}
        try:
            val_user = float(user_value.strip())
            val_correct = float(correct_value.strip())
            # Allow 0.01 tolerance for floating point rounding
            if abs(val_user - val_correct) <= 0.02:
                return {"is_correct": True, "marks": positive_marks, "status": "CORRECT"}
            else:
                return {"is_correct": False, "marks": -abs(negative_marks), "status": "INCORRECT"}
        except ValueError:
            if user_value.strip().lower() == correct_value.strip().lower():
                return {"is_correct": True, "marks": positive_marks, "status": "CORRECT"}
            return {"is_correct": False, "marks": -abs(negative_marks), "status": "INCORRECT"}

    @staticmethod
    def evaluate_msq(selected_option_ids: List[str], correct_option_ids: List[str], all_option_ids: List[str]) -> Dict[str, Any]:
        """
        Official UCEED MSQ Scoring Strategy:
        - Full Marks (+4): All correct options are chosen and NO incorrect option is chosen.
        - Partial Marks:
            * +3: 4 options are correct, but only 3 chosen (and NO incorrect option).
            * +2: 3 or more options are correct, but only 2 chosen (and NO incorrect option).
            * +1: 2 or more options are correct, but only 1 chosen (and NO incorrect option).
        - Negative Marks (-1): If ANY incorrect option is chosen.
        - Zero (0): Unattempted.
        """
        if not selected_option_ids:
            return {"is_correct": False, "marks": 0.0, "status": "UNATTEMPTED"}
        
        selected_set = set(selected_option_ids)
        correct_set = set(correct_option_ids)
        if not selected_set.issubset(set(all_option_ids)):
            return {"is_correct": False, "marks": -1.0, "status": "INCORRECT_PENALTY"}
        incorrect_set = set(all_option_ids) - correct_set
        
        # Check if any incorrect option was selected
        if selected_set.intersection(incorrect_set):
            return {"is_correct": False, "marks": -1.0, "status": "INCORRECT_PENALTY"}
        
        # Only correct options selected: determine partial or full marks
        matched_count = len(selected_set.intersection(correct_set))
        total_correct = len(correct_set)
        
        if matched_count == total_correct:
            return {"is_correct": True, "marks": 4.0, "status": "FULL_CORRECT"}
        elif total_correct == 4 and matched_count == 3:
            return {"is_correct": False, "marks": 3.0, "status": "PARTIAL_3"}
        elif total_correct >= 3 and matched_count == 2:
            return {"is_correct": False, "marks": 2.0, "status": "PARTIAL_2"}
        elif total_correct >= 2 and matched_count == 1:
            return {"is_correct": False, "marks": 1.0, "status": "PARTIAL_1"}
        
        return {"is_correct": False, "marks": -1.0, "status": "INCORRECT_PENALTY"}

    @staticmethod
    def evaluate_mcq(selected_option_id: Optional[str], correct_option_id: str, positive_marks: float = 3.0, negative_marks: float = 0.71) -> Dict[str, Any]:
        """Evaluates single-choice MCQ."""
        if not selected_option_id:
            return {"is_correct": False, "marks": 0.0, "status": "UNATTEMPTED"}
        
        if selected_option_id == correct_option_id:
            return {"is_correct": True, "marks": positive_marks, "status": "CORRECT"}
        else:
            return {"is_correct": False, "marks": -abs(negative_marks), "status": "INCORRECT"}
