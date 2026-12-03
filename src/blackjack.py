"""Консольна гра «Блекджек (21)»."""

import random

SUITS = ["♠", "♥", "♦", "♣"]
RANKS = ["2", "3", "4", "5", "6", "7", "8", "9", "10", "J", "Q", "K", "A"]

WIN = "win"
LOSE = "lose"
DRAW = "draw"

MESSAGES = {
    WIN: "Ви виграли!",
    LOSE: "Ви програли.",
    DRAW: "Нічия.",
}


class Card:
    """Гральна карта з номіналом і мастю."""

    def __init__(self, rank: str, suit: str) -> None:
        self.rank = rank
        self.suit = suit

    @property
    def value(self) -> int:
        """Повертає вартість карти: туз — 11, фігури — 10."""
        if self.rank == "A":
            return 11
        if self.rank in ("J", "Q", "K"):
            return 10
        return int(self.rank)

    def __str__(self) -> str:
        return f"{self.rank}{self.suit}"

    def __repr__(self) -> str:
        return f"Card('{self.rank}', '{self.suit}')"


class Deck:
    """Колода з 52 карт."""

    def __init__(self, shuffle: bool = True) -> None:
        self.cards: list[Card] = [
            Card(rank, suit) for suit in SUITS for rank in RANKS
        ]
        if shuffle:
            random.shuffle(self.cards)

    def draw(self) -> Card:
        """Бере верхню карту з колоди."""
        if not self.cards:
            raise ValueError("Колода порожня")
        return self.cards.pop()

    def __len__(self) -> int:
        return len(self.cards)


class Hand:
    """Карти гравця або дилера."""

    def __init__(self) -> None:
        self.cards: list[Card] = []

    def add_card(self, card: Card) -> None:
        """Додає карту в руку."""
        self.cards.append(card)

    def get_score(self) -> int:
        """Рахує очки. Туз вважається за 11, а за потреби — за 1."""
        score = sum(card.value for card in self.cards)
        aces = sum(1 for card in self.cards if card.rank == "A")
        while score > 21 and aces > 0:
            score -= 10
            aces -= 1
        return score

    def is_bust(self) -> bool:
        """Перебір: більше 21 очка."""
        return self.get_score() > 21

    def is_blackjack(self) -> bool:
        """Блекджек: рівно 21 очко на двох перших картах."""
        return len(self.cards) == 2 and self.get_score() == 21

    def __str__(self) -> str:
        return " ".join(str(card) for card in self.cards)


def show_hand(title: str, hand: Hand) -> None:
    """Виводить карти та очки руки."""
    print(f"{title}: {hand} (очки: {hand.get_score()})")


class Game:
    """Один раунд гри в блекджек."""

    def __init__(self) -> None:
        self.deck = Deck()
        self.player = Hand()
        self.dealer = Hand()

    def deal(self) -> None:
        """Роздає по дві карти гравцю та дилеру."""
        for _ in range(2):
            self.player.add_card(self.deck.draw())
            self.dealer.add_card(self.deck.draw())

    def player_turn(self) -> None:
        """Хід гравця: бере карти, поки не зупиниться або не програє."""
        while True:
            show_hand("Ваші карти", self.player)
            if self.player.is_bust() or self.player.get_score() == 21:
                break
            choice = input("1 — взяти карту, 2 — зупинитись: ").strip()
            if choice == "1":
                card = self.deck.draw()
                self.player.add_card(card)
                print(f"Ви взяли: {card}")
            elif choice == "2":
                break
            else:
                print("Введіть 1 або 2.")

    def dealer_turn(self) -> None:
        """Хід дилера: бере карти, поки очок менше 17."""
        while self.dealer.get_score() < 17:
            self.dealer.add_card(self.deck.draw())

    def get_result(self) -> str:
        """Порівнює руки та повертає WIN, LOSE або DRAW (для гравця)."""
        if self.player.is_bust():
            return LOSE
        if self.dealer.is_bust():
            return WIN
        player_bj = self.player.is_blackjack()
        dealer_bj = self.dealer.is_blackjack()
        if player_bj != dealer_bj:
            return WIN if player_bj else LOSE
        player_score = self.player.get_score()
        dealer_score = self.dealer.get_score()
        if player_score > dealer_score:
            return WIN
        if player_score < dealer_score:
            return LOSE
        return DRAW

    def play(self) -> str:
        """Проводить один раунд і повертає його результат."""
        self.deal()
        print(f"\nКарта дилера: {self.dealer.cards[0]} ?")
        self.player_turn()
        if not self.player.is_bust():
            self.dealer_turn()
        result = self.get_result()
        print()
        show_hand("Карти дилера", self.dealer)
        show_hand("Ваші карти", self.player)
        print(MESSAGES[result])
        return result


def main() -> None:
    """Запускає гру в циклі, поки гравець не вирішить вийти."""
    print("=== Блекджек (21) ===")
    try:
        while True:
            Game().play()
            answer = input("\nЗіграти ще раз? 1 — так, 2 — ні: ").strip()
            if answer != "1":
                break
    except (KeyboardInterrupt, EOFError):
        print()
    print("Дякуємо за гру!")


if __name__ == "__main__":
    main()