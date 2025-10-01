"""
Mock Data Generation Script for Testing.
Generates realistic app reviews and support emails with proper distributions.
"""

import pandas as pd
import random
from datetime import datetime, timedelta
from typing import List, Dict, Tuple
import os


class MockDataGenerator:
    """Generate realistic mock data for testing the feedback analysis system."""
    
    # Platforms and devices
    PLATFORMS = ['iOS', 'Android']
    IOS_DEVICES = [
        'iPhone 13', 'iPhone 13 Pro', 'iPhone 14', 'iPhone 14 Pro',
        'iPhone 12', 'iPhone SE', 'iPad Pro', 'iPad Air'
    ]
    ANDROID_DEVICES = [
        'Galaxy S21', 'Galaxy S22', 'Galaxy S23', 'Pixel 6', 'Pixel 7',
        'OnePlus 9', 'OnePlus 10', 'Xiaomi 12'
    ]
    
    # OS Versions
    IOS_VERSIONS = ['15.2', '15.5', '16.0', '16.2', '16.4', '17.0']
    ANDROID_VERSIONS = ['11', '12', '13', '14']
    
    # App versions
    APP_VERSIONS = ['2.1.0', '2.2.0', '2.2.5', '2.3.0', '2.3.1', '2.4.0']
    
    # User names
    FIRST_NAMES = [
        'John', 'Sarah', 'Mike', 'Emily', 'David', 'Lisa', 'Robert', 'Jennifer',
        'Chris', 'Amanda', 'Tom', 'Karen', 'Steve', 'Maria', 'Alex', 'Jessica',
        'Brian', 'Nicole', 'Kevin', 'Lauren', 'Daniel', 'Michelle', 'Ryan', 'Ashley'
    ]
    LAST_NAMES = [
        'Smith', 'Johnson', 'Williams', 'Brown', 'Jones', 'Garcia', 'Miller', 'Davis',
        'Rodriguez', 'Martinez', 'Hernandez', 'Lopez', 'Wilson', 'Anderson', 'Thomas'
    ]
    
    # Bug templates
    BUG_TEMPLATES = [
        # Critical bugs
        {
            'rating': 1,
            'category': 'Bug',
            'severity': 'Critical',
            'templates': [
                "App crashes immediately on startup on {device} running {os}. Can't use the app at all! Version {version}. URGENT!",
                "CRITICAL: Lost all my data after updating to version {version}! Everything is gone on my {device}. This is unacceptable!",
                "App completely broken on {os} {os_version}. Crashes every single time I try to open it. Using {device}. Fix ASAP!",
                "Cannot login after latest update version {version}. Getting error 'Authentication failed'. {device}, {os} {os_version}. Critical issue!",
                "Payment processing totally broken! Transaction fails every time with error 'Payment gateway timeout'. {device}. Lost multiple customers!",
            ]
        },
        # High severity bugs
        {
            'rating': 1,
            'category': 'Bug',
            'severity': 'High',
            'templates': [
                "App crashes when uploading photos on {device}. Steps to reproduce: 1) Open app 2) Go to profile 3) Tap upload 4) Select photo 5) Crash. {os} {os_version}, version {version}.",
                "Search function completely broken. Returns no results even for exact matches. Very frustrating! {device}, version {version}.",
                "App freezes when trying to sync data. Have to force close every time. {os} {os_version} on {device}.",
                "Login page won't load, just shows spinning wheel forever. {device} with {os} {os_version}. Version {version}.",
                "Export to PDF feature broken. Error message: 'Export failed - invalid format'. Tried multiple times on {device}.",
            ]
        },
        # Medium severity bugs
        {
            'rating': 2,
            'category': 'Bug',
            'severity': 'Medium',
            'templates': [
                "Slow performance when loading dashboard. Takes 10-15 seconds. {device}, {os} {os_version}. Version {version}.",
                "Button text overlaps with icon on settings page. UI issue on {device}. Not major but annoying.",
                "Notifications not working properly. Only get some notifications, not all. {os} {os_version}.",
                "Dark mode has some display issues. Some text is hard to read. {device}, version {version}.",
                "Search results take too long to load. Performance issue on {device}.",
            ]
        },
        # Low severity bugs
        {
            'rating': 3,
            'category': 'Bug',
            'severity': 'Low',
            'templates': [
                "Minor typo in help section. Says 'recieve' instead of 'receive'. Not urgent but should be fixed.",
                "Small UI glitch: button slightly misaligned on {device}. Cosmetic issue only.",
                "Icon color doesn't match theme in one screen. Minor visual inconsistency.",
                "Tooltip text gets cut off on smaller screens. {device}. Minor issue.",
            ]
        }
    ]
    
    # Feature request templates
    FEATURE_TEMPLATES = [
        {
            'rating': 4,
            'category': 'Feature Request',
            'demand': 'High',
            'templates': [
                "PLEASE add dark mode! It's essential for night use. Would love to see this feature ASAP!",
                "Need offline mode support urgently! Many users work without internet. This is a must-have feature!",
                "Calendar integration would be amazing! Please add support for Google Calendar and Outlook. Really need this!",
                "Must have export to PDF functionality. Essential for business users. Please implement this feature!",
                "Two-factor authentication is critical for security! Please add 2FA support as soon as possible!",
            ]
        },
        {
            'rating': 4,
            'category': 'Feature Request',
            'demand': 'Medium',
            'templates': [
                "Would love to see bulk edit operations. Currently have to edit one by one which is time-consuming.",
                "Please add keyboard shortcuts for common actions. Would improve productivity significantly.",
                "Widget support for home screen would be great! Quick access without opening the app.",
                "Would like to have custom themes and color schemes. Personalization is important.",
                "File attachment feature in chat would be useful. Currently can only send text.",
            ]
        },
        {
            'rating': 3,
            'category': 'Feature Request',
            'demand': 'Low',
            'templates': [
                "Maybe consider adding more emoji options? Just a suggestion.",
                "Could possibly add a tutorial for new users. Not urgent though.",
                "Nice to have: sound effects for notifications. Minor enhancement.",
                "Eventually might want to add themes. Low priority feature request.",
            ]
        }
    ]
    
    # Praise templates
    PRAISE_TEMPLATES = [
        {
            'rating': 5,
            'category': 'Praise',
            'templates': [
                "Love this app! Best productivity app I've ever used. The interface is beautiful and everything works perfectly!",
                "Excellent update! The new features are fantastic. Great job team! Highly recommend to everyone.",
                "Amazing app with incredible customer support. Thank you for the continuous improvements!",
                "Perfect app for my needs. Been using it for 6 months and it just keeps getting better. 5 stars!",
                "Outstanding performance and reliability. Never crashes, always fast. Best in class!",
            ]
        },
        {
            'rating': 4,
            'category': 'Praise',
            'templates': [
                "Great app overall! Very useful for daily tasks. Some room for improvement but really good.",
                "Really enjoying the new UI design. Much better than before. Keep up the good work!",
                "Good features and solid performance. Would recommend with minor reservations.",
                "Nice app with helpful features. User-friendly and reliable. 4 stars!",
            ]
        }
    ]
    
    # Complaint templates
    COMPLAINT_TEMPLATES = [
        {
            'rating': 1,
            'category': 'Complaint',
            'templates': [
                "Terrible app! Waste of time and money. Uninstalling immediately. Very disappointed!",
                "Horrible experience. Nothing works as advertised. Want a refund!",
                "Worst app ever. So many bugs and issues. Save your money and look elsewhere!",
                "Completely unusable. Frustrating and poorly designed. Regret downloading this!",
            ]
        },
        {
            'rating': 2,
            'category': 'Complaint',
            'templates': [
                "Very disappointing update. Was much better before. Going to switch to competitor.",
                "Not worth the price. Too many limitations and bugs. Expected much more.",
                "Frustrated with constant bugs. Used to be good but quality has gone downhill.",
            ]
        }
    ]
    
    # Spam templates
    SPAM_TEMPLATES = [
        {
            'rating': 5,
            'category': 'Spam',
            'templates': [
                "Click here for amazing deals! http://sketchy-site.com/offers Limited time only!",
                "Congratulations! You've won $1000! Visit www.scam.com to claim your prize!!!",
                "Work from home and make $5000/week! Click here now: http://spam.com",
                "Free crypto! Bitcoin giveaway! Visit our site now! www.crypto-scam.com",
            ]
        }
    ]
    
    def __init__(self, seed: int = 42):
        """Initialize generator with random seed for reproducibility."""
        random.seed(seed)
    
    def generate_app_reviews(self, count: int = 100) -> pd.DataFrame:
        """
        Generate realistic app store reviews.
        
        Args:
            count: Number of reviews to generate
            
        Returns:
            DataFrame with app reviews
        """
        reviews = []
        
        # Distribution: 30% bugs, 30% features, 20% praise, 15% complaints, 5% spam
        distributions = [
            ('Bug', 30),
            ('Feature Request', 30),
            ('Praise', 20),
            ('Complaint', 15),
            ('Spam', 5)
        ]
        
        review_id = 1
        base_date = datetime(2024, 1, 1)
        
        for category, percentage in distributions:
            num_reviews = int(count * percentage / 100)
            
            for i in range(num_reviews):
                # Select appropriate template
                if category == 'Bug':
                    template_group = random.choice(self.BUG_TEMPLATES)
                elif category == 'Feature Request':
                    template_group = random.choice(self.FEATURE_TEMPLATES)
                elif category == 'Praise':
                    template_group = random.choice(self.PRAISE_TEMPLATES)
                elif category == 'Complaint':
                    template_group = random.choice(self.COMPLAINT_TEMPLATES)
                else:  # Spam
                    template_group = random.choice(self.SPAM_TEMPLATES)
                
                template = random.choice(template_group['templates'])
                rating = template_group['rating']
                
                # Generate metadata
                platform = random.choice(self.PLATFORMS)
                if platform == 'iOS':
                    device = random.choice(self.IOS_DEVICES)
                    os_version = random.choice(self.IOS_VERSIONS)
                else:
                    device = random.choice(self.ANDROID_DEVICES)
                    os_version = random.choice(self.ANDROID_VERSIONS)
                
                app_version = random.choice(self.APP_VERSIONS)
                
                # Format template
                review_text = template.format(
                    device=device,
                    os=platform,
                    os_version=os_version,
                    version=app_version
                )
                
                # Generate user name
                user_name = f"{random.choice(self.FIRST_NAMES)} {random.choice(self.LAST_NAMES)[0]}."
                
                # Generate date
                days_offset = random.randint(0, 60)
                review_date = base_date + timedelta(days=days_offset)
                
                review = {
                    'review_id': f'R{review_id:03d}',
                    'platform': platform,
                    'rating': rating,
                    'review_text': review_text,
                    'user_name': user_name,
                    'date': review_date.strftime('%Y-%m-%d'),
                    'app_version': app_version,
                    'expected_category': category  # For validation
                }
                
                reviews.append(review)
                review_id += 1
        
        # Shuffle to mix categories
        random.shuffle(reviews)
        
        # Renumber IDs after shuffle
        for idx, review in enumerate(reviews, 1):
            review['review_id'] = f'R{idx:03d}'
        
        return pd.DataFrame(reviews)
    
    def generate_support_emails(self, count: int = 50) -> pd.DataFrame:
        """
        Generate realistic support email tickets.
        
        Args:
            count: Number of emails to generate
            
        Returns:
            DataFrame with support emails
        """
        emails = []
        
        # Email templates with subjects and bodies
        email_templates = [
            # Bugs
            {
                'category': 'Bug',
                'priority': 'Critical',
                'subjects': [
                    'URGENT: App crashes on startup',
                    'Critical: Cannot access my account',
                    'Data loss after update - HELP!',
                    'Payment processing completely broken'
                ],
                'bodies': [
                    'The app crashes immediately when I try to open it. Started happening after the latest update. I\'m on {device} with {os} {os_version}. Can\'t access any of my data! This is urgent - please help ASAP!',
                    'I cannot login to my account. Keep getting error "Invalid credentials" even though my password is correct. Tried resetting password but the link doesn\'t work. Version {version}.',
                    'After updating to version {version}, all my saved projects disappeared! This is a disaster. I had important work saved. Please help me recover my data immediately!',
                    'Payment processing is completely broken. Every transaction fails with error "Gateway timeout". This is costing us money! {device}, version {version}. Need immediate fix!'
                ]
            },
            {
                'category': 'Bug',
                'priority': 'High',
                'subjects': [
                    'Search function not working',
                    'Sync issues between devices',
                    'Export feature broken',
                    'Notifications not arriving'
                ],
                'bodies': [
                    'The search function returns no results even when searching for items I know exist. This is making the app very difficult to use. Running version {version} on {device}.',
                    'My data doesn\'t sync between my phone and tablet. Changes made on one device don\'t appear on the other. Both running latest version {version}.',
                    'When I try to export data to CSV, I get an error: "Export failed - invalid format". Tried multiple times with same result. {device} with {os} {os_version}.',
                    'Push notifications stopped working after the update. Email notifications work fine but not getting any push notifications. {os} {os_version}.'
                ]
            },
            # Feature requests
            {
                'category': 'Feature Request',
                'priority': 'High',
                'subjects': [
                    'Feature Request: Dark Mode',
                    'Need: Offline mode support',
                    'Request: Calendar integration',
                    'Suggestion: Two-factor authentication'
                ],
                'bodies': [
                    'Please add dark mode support! It\'s 2024 and this is a must-have feature. Night mode would make the app so much better for evening use. This is highly requested!',
                    'I really need offline mode. I often work without internet connection and can\'t access my data. This would be a game-changer for many users.',
                    'Would love to see integration with Google Calendar and Outlook. Being able to sync events would be incredibly useful. Please consider this feature!',
                    'For security-conscious users, two-factor authentication is essential. Please add 2FA support with authenticator apps. This is critical for business accounts.'
                ]
            },
            {
                'category': 'Feature Request',
                'priority': 'Medium',
                'subjects': [
                    'Suggestion: Bulk operations',
                    'Feature idea: Custom themes',
                    'Request: Keyboard shortcuts',
                    'Enhancement: Better search filters'
                ],
                'bodies': [
                    'It would be great to have bulk edit and delete operations instead of doing things one at a time. Would save a lot of time!',
                    'Please add support for custom themes and color schemes. Would love to personalize the app to match my style.',
                    'Keyboard shortcuts would really improve productivity. Shortcuts for common actions like save, search, new item, etc.',
                    'The search feature could use more filters. Would like to filter by date range, category, tags, etc.'
                ]
            },
            # Praise
            {
                'category': 'Praise',
                'priority': 'Low',
                'subjects': [
                    'Excellent app!',
                    'Thank you for great support',
                    'Love the new update',
                    'Best app in its category'
                ],
                'bodies': [
                    'Just wanted to say this is an excellent app! Everything works smoothly and the interface is beautiful. Keep up the great work!',
                    'Thank you so much for the quick support response. Your team resolved my issue within hours. Outstanding customer service!',
                    'The new update is fantastic! Love all the new features especially the improved UI. Great job team!',
                    'This is by far the best app in its category. Been using it for a year and it just keeps getting better. Highly recommended!'
                ]
            },
            # Complaints
            {
                'category': 'Complaint',
                'priority': 'Medium',
                'subjects': [
                    'Very disappointed with recent update',
                    'App has too many bugs',
                    'Not worth the subscription price',
                    'Considering switching to competitor'
                ],
                'bodies': [
                    'The recent update made things worse, not better. More bugs now than before. Very disappointed as I\'ve been a loyal user for 2 years.',
                    'This app has way too many bugs. Every update seems to break something new. Getting really frustrated with the quality.',
                    'Not worth the $9.99/month subscription. Limited features and constant issues. Expected much more for this price.',
                    'Seriously considering switching to [competitor]. They have better features and fewer bugs. You need to step up your game.'
                ]
            }
        ]
        
        email_id = 1
        base_date = datetime(2024, 1, 1)
        
        for i in range(count):
            # Select random template group
            template_group = random.choice(email_templates)
            
            # Select random template
            subject = random.choice(template_group['subjects'])
            body_template = random.choice(template_group['bodies'])
            
            # Generate metadata
            platform = random.choice(self.PLATFORMS)
            if platform == 'iOS':
                device = random.choice(self.IOS_DEVICES)
                os_version = random.choice(self.IOS_VERSIONS)
            else:
                device = random.choice(self.ANDROID_DEVICES)
                os_version = random.choice(self.ANDROID_VERSIONS)
            
            app_version = random.choice(self.APP_VERSIONS)
            
            # Format body
            body = body_template.format(
                device=device,
                os=platform,
                os_version=os_version,
                version=app_version
            )
            
            # Generate email
            first_name = random.choice(self.FIRST_NAMES).lower()
            last_name = random.choice(self.LAST_NAMES).lower()
            sender_email = f"{first_name}.{last_name}@example.com"
            
            # Generate timestamp
            days_offset = random.randint(0, 60)
            hours_offset = random.randint(8, 20)
            minutes_offset = random.randint(0, 59)
            timestamp = base_date + timedelta(days=days_offset, hours=hours_offset, minutes=minutes_offset)
            
            email = {
                'email_id': f'E{email_id:03d}',
                'subject': subject,
                'body': body,
                'sender_email': sender_email,
                'timestamp': timestamp.strftime('%Y-%m-%d %H:%M:%S'),
                'priority': template_group['priority'],
                'expected_category': template_group['category']  # For validation
            }
            
            emails.append(email)
            email_id += 1
        
        return pd.DataFrame(emails)
    
    def generate_expected_classifications(
        self,
        reviews_df: pd.DataFrame,
        emails_df: pd.DataFrame
    ) -> pd.DataFrame:
        """
        Generate expected classifications for validation.
        
        Args:
            reviews_df: Generated reviews DataFrame
            emails_df: Generated emails DataFrame
            
        Returns:
            DataFrame with expected classifications
        """
        classifications = []
        
        # From reviews
        for _, row in reviews_df.iterrows():
            classifications.append({
                'source_id': row['review_id'],
                'source_type': 'app_review',
                'text': row['review_text'],
                'expected_category': row['expected_category'],
                'rating': row['rating']
            })
        
        # From emails
        for _, row in emails_df.iterrows():
            classifications.append({
                'source_id': row['email_id'],
                'source_type': 'support_email',
                'text': row['subject'] + ' ' + row['body'],
                'expected_category': row['expected_category'],
                'priority': row['priority']
            })
        
        return pd.DataFrame(classifications)
    
    def save_mock_data(self, output_dir: str = 'data/mock'):
        """
        Generate and save all mock data files.
        
        Args:
            output_dir: Output directory for generated files
        """
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        print("Generating mock data...")
        print("=" * 80)
        
        # Generate app reviews (100 items)
        print("\n📱 Generating app store reviews...")
        reviews_df = self.generate_app_reviews(100)
        
        # Remove expected_category before saving (keep for validation file)
        reviews_export = reviews_df.drop(columns=['expected_category'])
        reviews_file = output_path / 'app_store_reviews.csv'
        reviews_export.to_csv(reviews_file, index=False)
        
        print(f"✅ Generated {len(reviews_df)} app reviews")
        print(f"   Saved to: {reviews_file}")
        print(f"   Distribution:")
        for cat, count in reviews_df['expected_category'].value_counts().items():
            print(f"   - {cat:20s}: {count:3d} ({count/len(reviews_df)*100:.1f}%)")
        
        # Generate support emails (50 items)
        print("\n📧 Generating support emails...")
        emails_df = self.generate_support_emails(50)
        
        # Remove expected_category before saving
        emails_export = emails_df.drop(columns=['expected_category'])
        emails_file = output_path / 'support_emails.csv'
        emails_export.to_csv(emails_file, index=False)
        
        print(f"✅ Generated {len(emails_df)} support emails")
        print(f"   Saved to: {emails_file}")
        print(f"   Distribution:")
        for cat, count in emails_df['expected_category'].value_counts().items():
            print(f"   - {cat:20s}: {count:3d} ({count/len(emails_df)*100:.1f}%)")
        
        # Generate expected classifications
        print("\n🎯 Generating expected classifications...")
        classifications_df = self.generate_expected_classifications(reviews_df, emails_df)
        classifications_file = output_path / 'expected_classifications.csv'
        classifications_df.to_csv(classifications_file, index=False)
        
        print(f"✅ Generated {len(classifications_df)} classification records")
        print(f"   Saved to: {classifications_file}")
        
        # Summary
        print("\n" + "=" * 80)
        print("📊 GENERATION SUMMARY")
        print("=" * 80)
        print(f"\nTotal items generated: {len(reviews_df) + len(emails_df)}")
        print(f"  - App reviews: {len(reviews_df)}")
        print(f"  - Support emails: {len(emails_df)}")
        print(f"  - Validation records: {len(classifications_df)}")
        
        print(f"\nOutput files:")
        print(f"  ✅ {reviews_file}")
        print(f"  ✅ {emails_file}")
        print(f"  ✅ {classifications_file}")
        
        print("\n✨ Mock data generation complete!")
        print("\nNext steps:")
        print("  1. Test with: python main.py data/mock/app_store_reviews.csv --report")
        print("  2. Validate: Compare classifications with expected_classifications.csv")
        print("  3. Use in dashboard: streamlit run ui/dashboard_new.py")
        
        return reviews_file, emails_file, classifications_file


def main():
    """Main entry point for data generation."""
    print("\n" + "=" * 80)
    print(" " * 25 + "MOCK DATA GENERATOR")
    print("=" * 80 + "\n")
    
    generator = MockDataGenerator(seed=42)
    generator.save_mock_data('data/mock')


if __name__ == "__main__":
    main()

