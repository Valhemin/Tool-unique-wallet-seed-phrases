try:
    from eth_account import Account
    import binascii
except ImportError:
    print("Required libraries not found. Installing...")
    import subprocess
    subprocess.check_call(["pip", "install", "eth-account"])
    from eth_account import Account
    import binascii

def is_seed_phrase(text):
    """Check if the text is likely a seed phrase (typically 12-24 words separated by spaces)"""
    # Simple heuristic: contains spaces and has 12-24 words
    if ' ' in text:
        word_count = len(text.split())
        return 12 <= word_count <= 24
    return False

def get_private_key_from_seed(seed_phrase):
    """Convert a seed phrase to a private key using the same standard as MetaMask"""
    try:
        # Enable HD wallet features
        Account.enable_unaudited_hdwallet_features()
        
        # Generate account from mnemonic (BIP-39 standard, same as MetaMask)
        account = Account.from_mnemonic(seed_phrase)
        
        # Get private key and remove '0x' prefix
        private_key = account.key.hex()[2:]
        
        return private_key
    except Exception as e:
        print(f"Error converting seed phrase: {str(e)}")
        return None

def process_wallet_data(input_file='wallet.txt', error_file='walletError.txt', success_file='walletSuccess.txt'):
    # Dictionary to store seed phrase -> profiles mapping
    seed_to_profiles = {}
    
    # Dictionary to store private key -> profiles mapping
    key_to_profiles = {}
    
    # Read the input file and process
    with open(input_file, 'r', encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
                
            # Parse the line
            parts = line.split('|')
            if len(parts) != 2:
                print(f"Warning: Invalid line format: {line}")
                continue
                
            profile, value = parts
            
            # Check if it's a seed phrase or a private key
            if is_seed_phrase(value):
                # It's a seed phrase
                if value in seed_to_profiles:
                    seed_to_profiles[value].append(profile)
                else:
                    seed_to_profiles[value] = [profile]
                    
                # Also derive the private key and track it
                private_key = get_private_key_from_seed(value)
                if private_key:
                    if private_key in key_to_profiles:
                        key_to_profiles[private_key].append((profile, value, True))  # True indicates it's from a seed
                    else:
                        key_to_profiles[private_key] = [(profile, value, True)]
            else:
                # It's a private key
                if value in key_to_profiles:
                    key_to_profiles[value].append((profile, value, False))  # False indicates it's not from a seed
                else:
                    key_to_profiles[value] = [(profile, value, False)]
    
    # Prepare output files
    with open(error_file, 'w', encoding='utf-8') as error_f, open(success_file, 'w', encoding='utf-8') as success_f:
        # First, check for duplicate seed phrases
        duplicate_seeds = 0
        for seed, profiles in seed_to_profiles.items():
            if len(profiles) > 1:
                # This seed phrase is used by multiple profiles
                for profile in profiles:
                    error_f.write(f"{profile}|{seed}\n")
                duplicate_seeds += 1
        
        # Track unique private keys
        unique_keys = []
        duplicate_keys = 0
        
        # Check for duplicate private keys
        for key, profile_data in key_to_profiles.items():
            if len(profile_data) > 1:
                # This private key is used by multiple profiles
                for profile, original, is_from_seed in profile_data:
                    # Only write to error file if it wasn't already written due to duplicate seed
                    if not is_from_seed or len(seed_to_profiles.get(original, [])) <= 1:
                        error_f.write(f"{profile}|{key}\n")
                duplicate_keys += 1
            else:
                # This is a unique private key
                profile, original, is_from_seed = profile_data[0]
                # Only add to unique list if it wasn't from a duplicate seed
                if not is_from_seed or len(seed_to_profiles.get(original, [])) <= 1:
                    unique_keys.append(key)
        
        # Write unique private keys to the success file (no profile prefixes)
        for key in unique_keys:
            success_f.write(f"{key}\n")
    
    # Print summary
    total_profiles = len(set([profile for profiles in key_to_profiles.values() for profile, _, _ in profiles]))
    print(f"Total profiles processed: {total_profiles}")
    print(f"Number of duplicate seed phrases: {duplicate_seeds}")
    print(f"Number of duplicate private keys: {duplicate_keys}")
    print(f"Number of unique private keys saved: {len(unique_keys)}")

if __name__ == "__main__":
    process_wallet_data()
