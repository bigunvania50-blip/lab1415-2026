import unittest
from unittest.mock import patch

from blackjack import DRAW, LOSE, WIN, Card, Deck, Game, Hand


def make_hand(*ranks: str) -> Hand:
    """Створює руку з карт із заданими номіналами."""
    hand = Hand()
    for rank in ranks:
        hand.add_card(Card(rank, "♠"))
    return hand


def stack_deck(game: Game, *ranks: str) -> None:
    """Кладе в колоду карти так, щоб їх було взято у вказаному порядку."""
    game.deck.cards = [Card(rank, "♠") for rank in reversed(ranks)]


def play_with_input(game: Game, answers: list) -> str:
    """Проводить раунд, підставляючи відповіді гравця замість input()."""
    with patch("builtins.input", side_effect=answers):
        with patch("builtins.print"):
            return game.play()


def make_game(player_ranks: tuple, dealer_ranks: tuple) -> Game:
    """Створює гру з готовими руками гравця та дилера."""
    game = Game()
    game.player = make_hand(*player_ranks)
    game.dealer = make_hand(*dealer_ranks)
    return game


class TestCard(unittest.TestCase):
    def test_number_card_value(self):
        self.assertEqual(Card("7", "♠").value, 7)
        self.assertEqual(Card("10", "♥").value, 10)

    def test_face_card_value(self):
        for rank in ("J", "Q", "K"):
            self.assertEqual(Card(rank, "♦").value, 10)

    def test_ace_value(self):
        self.assertEqual(Card("A", "♣").value, 11)

    def test_str_and_repr(self):
        card = Card("K", "♥")
        self.assertEqual(str(card), "K♥")
        self.assertEqual(repr(card), "Card('K', '♥')")


class TestDeck(unittest.TestCase):
    def test_deck_has_52_cards(self):
        self.assertEqual(len(Deck()), 52)

    def test_all_cards_are_unique(self):
        deck = Deck()
        unique = {str(card) for card in deck.cards}
        self.assertEqual(len(unique), 52)

    def test_draw_removes_card(self):
        deck = Deck()
        card = deck.draw()
        self.assertIsInstance(card, Card)
        self.assertEqual(len(deck), 51)

    def test_draw_from_empty_deck(self):
        deck = Deck()
        deck.cards = []
        with self.assertRaises(ValueError):
            deck.draw()


class TestHand(unittest.TestCase):
    def test_simple_score(self):
        self.assertEqual(make_hand("5", "9").get_score(), 14)

    def test_face_cards_score(self):
        self.assertEqual(make_hand("K", "Q").get_score(), 20)

    def test_ace_counts_as_11(self):
        self.assertEqual(make_hand("A", "6").get_score(), 17)

    def test_ace_counts_as_1(self):
        self.assertEqual(make_hand("A", "9", "5").get_score(), 15)

    def test_two_aces(self):
        self.assertEqual(make_hand("A", "A").get_score(), 12)

    def test_two_aces_and_nine(self):
        self.assertEqual(make_hand("A", "A", "9").get_score(), 21)

    def test_bust(self):
        self.assertTrue(make_hand("K", "Q", "5").is_bust())

    def test_21_is_not_bust(self):
        self.assertFalse(make_hand("K", "5", "6").is_bust())

    def test_blackjack(self):
        self.assertTrue(make_hand("A", "K").is_blackjack())

    def test_three_cards_21_is_not_blackjack(self):
        self.assertFalse(make_hand("5", "6", "10").is_blackjack())

    def test_str(self):
        self.assertEqual(str(make_hand("A", "K")), "A♠ K♠")


class TestGame(unittest.TestCase):
    def test_deal(self):
        game = Game()
        stack_deck(game, "2", "3", "4", "5", "6", "7")
        game.deal()
        self.assertEqual([c.rank for c in game.player.cards], ["2", "4"])
        self.assertEqual([c.rank for c in game.dealer.cards], ["3", "5"])
        self.assertEqual(len(game.deck), 2)

    def test_deal_from_full_deck(self):
        game = Game()
        game.deal()
        self.assertEqual(len(game.player.cards), 2)
        self.assertEqual(len(game.dealer.cards), 2)
        self.assertEqual(len(game.deck), 48)

    def test_dealer_draws_until_17(self):
        game = make_game(("10", "8"), ("10", "6"))
        stack_deck(game, "5", "K")
        game.dealer_turn()
        self.assertEqual(game.dealer.get_score(), 21)
        self.assertEqual(len(game.deck), 1)

    def test_dealer_stops_on_17(self):
        game = make_game(("10", "8"), ("10", "7"))
        stack_deck(game, "5")
        game.dealer_turn()
        self.assertEqual(len(game.dealer.cards), 2)

    def test_player_bust_loses(self):
        game = make_game(("K", "Q", "5"), ("10", "7"))
        self.assertEqual(game.get_result(), LOSE)

    def test_dealer_bust_wins(self):
        game = make_game(("10", "5"), ("K", "Q", "5"))
        self.assertEqual(game.get_result(), WIN)

    def test_higher_score_wins(self):
        game = make_game(("10", "9"), ("10", "7"))
        self.assertEqual(game.get_result(), WIN)

    def test_lower_score_loses(self):
        game = make_game(("10", "7"), ("10", "9"))
        self.assertEqual(game.get_result(), LOSE)

    def test_equal_score_is_draw(self):
        game = make_game(("10", "8"), ("9", "9"))
        self.assertEqual(game.get_result(), DRAW)

    def test_blackjack_beats_21(self):
        game = make_game(("A", "K"), ("5", "6", "10"))
        self.assertEqual(game.get_result(), WIN)

    def test_two_blackjacks_is_draw(self):
        game = make_game(("A", "K"), ("A", "Q"))
        self.assertEqual(game.get_result(), DRAW)

    def test_play_stand(self):
        game = Game()
        stack_deck(game, "10", "10", "9", "7")
        result = play_with_input(game, ["2"])
        self.assertEqual(result, WIN)

    def test_play_hit_and_bust(self):
        game = Game()
        stack_deck(game, "10", "10", "6", "7", "K")
        result = play_with_input(game, ["1"])
        self.assertEqual(result, LOSE)
        self.assertEqual(len(game.player.cards), 3)

    def test_play_invalid_input_then_stand(self):
        game = Game()
        stack_deck(game, "10", "10", "9", "7")
        result = play_with_input(game, ["abc", "2"])
        self.assertEqual(result, WIN)


if __name__ == "__main__":
    unittest.main()