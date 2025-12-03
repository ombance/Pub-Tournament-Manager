"""
Unit tests for services
"""
import unittest
from models.tournament_state import TournamentState
from services.tournament_service import TournamentService
from models.exceptions import PlayerExistsError, InsufficientPlayersError
from i18n.translator import Translator


class TestTournamentService(unittest.TestCase):
    """Test TournamentService"""
    
    def setUp(self):
        self.state = TournamentState()
        self.translator = Translator()
        self.service = TournamentService(self.state, self.translator)
    
    def test_add_player_duplicate(self):
        """Test adding duplicate player"""
        self.service.add_player("Test", "🎲")
        
        with self.assertRaises(PlayerExistsError):
            self.service.add_player("Test", "🤖")
    
    def test_start_tournament(self):
        """Test starting tournament"""
        # Add enough players
        for i in range(3):
            self.service.add_player(f"Player{i}", "🎲")
        
        # Start tournament
        self.service.start_tournament()
        
        # Check state
        self.assertEqual(self.state.round_number, 1)
        self.assertTrue(len(self.state.current_tables) > 0)
    
    def test_start_tournament_insufficient_players(self):
        """Test starting with insufficient players"""
        self.service.add_player("Solo", "🎲")
        
        with self.assertRaises(InsufficientPlayersError):
            self.service.start_tournament()
    
    def test_process_round_results(self):
        """Test processing round results"""
        # Setup tournament with players
        for i in range(4):
            self.service.add_player(f"Player{i}", "🎲")
        
        self.service.start_tournament()
        
        # Get first table
        table = self.state.current_tables[0]
        player_name = table[0].name
        
        # Process round with this player as loser
        selections = {0: player_name}
        eliminated, damaged = self.service.process_round_results(selections)
        
        # Check results
        if eliminated:
            self.assertEqual(len(eliminated), 1)
            self.assertEqual(eliminated[0].name, player_name)
        else:
            self.assertEqual(len(damaged), 1)
            self.assertEqual(damaged[0].name, player_name)
        
        # Should be in intermission state
        self.assertTrue(self.state.is_intermission_state)


if __name__ == '__main__':
    unittest.main()