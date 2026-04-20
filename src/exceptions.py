
class CustomException(Exception):
    ...

class ShortCodeDecodeError(CustomException):
    def __init__(self, short_code: str):
        self.short_code = short_code
        super().__init__(f'Short_code {short_code} cannot be decoded')

