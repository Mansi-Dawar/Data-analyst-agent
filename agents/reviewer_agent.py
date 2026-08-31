def review_answer(answer):

    # handle empty or None answer
    if not answer or not answer.strip():
        return "Answer is empty. Please provide a valid response."
    answer = answer.strip()
    # check very short ands
    if len(answer) < 20:
        return "Answer is too short. Please generate a better response."
 
    return answer + "\n\n✅ Reviewed by Reviewer Agent."