class SeqGen:
    """
    A class to generate unique sequence numbers, persisting the current sequence to a file.
    """

    def __init__(self, file_path: str = "sequence.txt"):
        """
        Initialize the sequence generator.

        :param file_path: Path to the file where the sequence number is stored.
        """
        self.file_path = file_path
        self.current = self.load()

    def load(self) -> int:
        """
        Load the current sequence number from the file.

        :return: The current sequence number, or 0 if the file doesn't exist or is invalid.
        """
        try:
            with open(self.file_path, 'r') as f:
                return int(f.read().strip())
        except (FileNotFoundError, ValueError):
            return 0

    def save(self):
        """
        Save the current sequence number to the file.
        """
        with open(self.file_path, 'w') as f:
            f.write(str(self.current))

    def get_next(self) -> int:
        """
        Generate and return the next unique sequence number.

        :return: The next sequence number.
        """
        self.current += 1
        self.save()
        return self.current


# Example usage
if __name__ == "__main__":
    seq_gen = SeqGen()
    print(f"Next sequence: {seq_gen.get_next()}")
    print(f"Next sequence: {seq_gen.get_next()}")
