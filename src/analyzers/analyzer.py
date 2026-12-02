
class Analyzer:

    def __init__(self, _data: str):
        self._data = _data
        self._history = []

    def __call__(self, transformer):
        '''Применяет преобазователь к тексту и добавляет его название в историю''' 
        self._data = transformer(self._data)
        self._history.append(transformer.__name__)
        return self._data

    def __len__(self):
        '''Позволяет возвращать длину текста'''
        return len(self._data)

    def __str__(self):
        '''Вывод текста'''
        if len(self._data) > 50:
            return self._data[:50] + '...'
        return self._data

    def history(self):
        '''Вывод истории'''
        return self._history

    @property
    def data(self):
        '''Геттер для текста'''
        return self._data

    def stats(self):
        '''Вывод статистики по тексту'''
        words = self._data.split()
        longest = ''
        for word in words:
            if len(word) > len(longest):
                longest = word
        return {
            'lines': len(self._data.splitlines()),
            'words': len(words),
            'chars': len(self._data),
            'unique_words': len(set(words)),
            'longest_word': longest,
    }