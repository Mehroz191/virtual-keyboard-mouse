from collections import deque, Counter


class Referee:
    def __init__(self, window=5, min_votes=3):
        self.history = deque(maxlen=window)
        self.min_votes = min_votes
        self.current = None

    def update(self, label):
        self.history.append(label)
        winner, votes = Counter(self.history).most_common(1)[0]
        if votes >= self.min_votes:
            new = winner
        else:
            new = self.current
        changed = new != self.current
        self.current = new
        return new, changed

    def reset(self):
        self.history.clear()
        self.current = None