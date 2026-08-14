def luhn_checksum_is_valid(card_number: str) -> bool:
    def digits_of(n):
        return [int(d) for d in n]
    digits = digits_of(card_number)
    odd_digits = digits[-1::-2]
    even_digits = digits[-2::-2]
    total = sum(odd_digits)
    for d in even_digits:
        total += sum(digits_of(str(d*2)))
    return total % 10 == 0
