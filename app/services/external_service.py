import random
import logging
from datetime import datetime, timezone, timedelta
from typing import List
import asyncio

from app.models.shift_code import ShiftCode, Reward

logger = logging.getLogger(__name__)


class ExternalService:
    """Service for fetching SHIFT codes from external sources."""
    
    def __init__(self):
        """Initialize the external service."""
        pass
    
    async def fetch_new_codes_async(self) -> List[ShiftCode]:
        """
        Asynchronously fetch new SHIFT codes from external sources.
        This is a mock implementation that generates random codes.
        
        Returns:
            List[ShiftCode]: List of new codes found
        """
        return await asyncio.to_thread(self.fetch_new_codes)
    
    def fetch_new_codes(self) -> List[ShiftCode]:
        """
        Fetch new SHIFT codes from external sources.
        This is a mock implementation that generates random codes.
        
        Returns:
            List[ShiftCode]: List of new codes found
        """
        logger.info("Fetching new codes from mock external sources")
        
        try:
            # Simulate API call delay
            import time
            time.sleep(0.1)
            
            # Generate mock codes
            mock_codes = self._generate_mock_codes()
            
            logger.info(f"Fetched {len(mock_codes)} codes from external sources")
            return mock_codes
            
        except Exception as e:
            logger.error(f"Error fetching codes from external sources: {e}")
            raise
    
    def _generate_mock_codes(self) -> List[ShiftCode]:
        """
        Generate mock SHIFT codes for testing.
        
        Returns:
            List[ShiftCode]: List of mock codes
        """
        # Randomize number of codes returned (0-5)
        num_codes = random.randint(0, 5)
        codes = []
        
        # Mock code patterns and rewards
        code_prefixes = ["BL4-", "SHIFT-", "GOLD-", "LOOT-", "EPIC-", "RARE-"]
        reward_types = ["Golden Key", "Cosmetic", "Weapon", "Currency", "XP Boost", "Skin"]
        reward_descriptions = {
            "Golden Key": [
                "Golden key for special chests",
                "Key to unlock rare loot",
                "Precious golden key",
                "Special vault key"
            ],
            "Cosmetic": [
                "Character skin pack",
                "Vehicle customization",
                "Weapon charm",
                "Player badge"
            ],
            "Weapon": [
                "Legendary assault rifle",
                "Epic shotgun",
                "Rare pistol",
                "Unique sniper rifle"
            ],
            "Currency": [
                "In-game currency bonus",
                "Eridium pack",
                "Cash reward",
                "Premium currency"
            ],
            "XP Boost": [
                "Experience multiplier",
                "Double XP token",
                "Learning enhancement",
                "Skill point bonus"
            ],
            "Skin": [
                "Character appearance",
                "Weapon skin",
                "Vehicle paint job",
                "Equipment theme"
            ]
        }
        
        now = datetime.now(timezone.utc)
        
        for i in range(num_codes):
            # Generate random code
            prefix = random.choice(code_prefixes)
            code_suffix = self._generate_code_suffix()
            code_string = f"{prefix}{code_suffix}"
            
            # Generate random rewards (1-3 rewards per code)
            num_rewards = random.randint(1, 3)
            rewards = []
            
            for _ in range(num_rewards):
                reward_type = random.choice(reward_types)
                description = random.choice(reward_descriptions[reward_type])
                quantity = random.randint(1, 10) if reward_type in ["Golden Key", "Currency"] else 1
                
                rewards.append(Reward(
                    type=reward_type,
                    description=description,
                    quantity=quantity
                ))
            
            # Random active time (now to 24 hours from now)
            active_at = now + timedelta(hours=random.randint(0, 24))
            
            # Random expiration (None for permanent, or 1-90 days from active)
            expiration = None
            if random.random() > 0.2:  # 80% chance of having expiration
                days_until_expiration = random.randint(1, 90)
                expiration = active_at + timedelta(days=days_until_expiration)
            
            codes.append(ShiftCode(
                code=code_string,
                expiration=expiration,
                rewards=rewards,
                active_at=active_at
            ))
        
        return codes
    
    def _generate_code_suffix(self) -> str:
        """
        Generate a random code suffix.
        
        Returns:
            str: Random code suffix like "ABCD-EFGH"
        """
        import string
        
        def random_group():
            return ''.join(random.choices(string.ascii_uppercase + string.digits, k=4))
        
        return f"{random_group()}-{random_group()}"
    
    def simulate_borderlands_api(self) -> List[dict]:
        """
        Simulate what a real Borderlands API response might look like.
        This would be replaced with actual API calls in production.
        
        Returns:
            List[dict]: Mock API response data
        """
        logger.info("Simulating Borderlands SHIFT code API call")
        
        # Mock API response structure
        mock_response = []
        
        # Generate some realistic looking data
        sample_codes = [
            {
                "code": "BL4-LAUNCH-WEEK",
                "title": "Launch Week Special",
                "description": "Celebrate the launch of Borderlands 4!",
                "rewards": [
                    {"type": "Golden Key", "amount": 5},
                    {"type": "Currency", "amount": 10000}
                ],
                "start_date": "2024-01-15T00:00:00Z",
                "end_date": "2024-02-15T23:59:59Z",
                "status": "active"
            },
            {
                "code": "SHIFT-COMMUNITY-001",
                "title": "Community Milestone",
                "description": "Thanks for being an awesome community!",
                "rewards": [
                    {"type": "Cosmetic", "amount": 1}
                ],
                "start_date": "2024-01-10T12:00:00Z",
                "end_date": None,  # Permanent
                "status": "active"
            }
        ]
        
        # Randomly include some of these codes
        for code_data in sample_codes:
            if random.random() > 0.3:  # 70% chance to include each code
                mock_response.append(code_data)
        
        return mock_response
    
    def convert_api_response_to_shift_codes(self, api_data: List[dict]) -> List[ShiftCode]:
        """
        Convert API response data to ShiftCode objects.
        This would handle the mapping from external API format to our internal format.
        
        Args:
            api_data: Raw API response data
            
        Returns:
            List[ShiftCode]: Converted SHIFT codes
        """
        codes = []
        
        for item in api_data:
            try:
                # Convert rewards
                rewards = []
                for reward_data in item.get("rewards", []):
                    rewards.append(Reward(
                        type=reward_data["type"],
                        description=item.get("description", f"{reward_data['type']} reward"),
                        quantity=reward_data.get("amount", 1)
                    ))
                
                # Convert dates
                active_at = datetime.fromisoformat(
                    item["start_date"].replace('Z', '+00:00')
                )
                
                expiration = None
                if item.get("end_date"):
                    expiration = datetime.fromisoformat(
                        item["end_date"].replace('Z', '+00:00')
                    )
                
                codes.append(ShiftCode(
                    code=item["code"],
                    expiration=expiration,
                    rewards=rewards,
                    active_at=active_at
                ))
                
            except Exception as e:
                logger.warning(f"Failed to convert API item to ShiftCode: {e}")
                continue
        
        return codes
