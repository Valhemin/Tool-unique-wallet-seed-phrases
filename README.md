# Wallet Key Validator

A tool to process wallet data, identify duplicates, and extract unique private keys.

## Purpose

This tool processes a list of wallet entries (profile+key pairs) to:
1. Identify seed phrases and extract their private keys
2. Detect duplicate seed phrases and private keys
3. Generate a clean list of unique private keys for further use

## Features

- Detects and converts seed phrases to private keys (using MetaMask-compatible standards)
- Identifies duplicate seed phrases and private keys
- Extracts and saves unique private keys
- Provides detailed statistics on the processed data

## Requirements

- Python 3.6 or higher
- eth-account package (automatically installed if missing)

## Input File Format

The tool expects an input file named `wallet.txt` with the following format:
```
profile_name|key_or_seed_phrase
profile_name2|key_or_seed_phrase2
...
```

Where:
- `profile_name` is a unique identifier for the profile
- `key_or_seed_phrase` can be either:
  - A private key (hexadecimal string without spaces)
  - A seed phrase (12-24 words separated by spaces)

## Output Files

The tool produces two output files:

1. `walletError.txt`: Contains profiles with duplicate seed phrases or private keys
   - Format: `profile|seed_phrase` or `profile|private_key`

2. `walletSuccess.txt`: Contains only unique private keys
   - Format: `private_key` (one per line, no profile names)

## Usage

Run the script using Python:

```
python main.py
```

By default, the script reads from `wallet.txt` and outputs to `walletError.txt` and `walletSuccess.txt` in the same directory.

### Customizing File Paths

You can customize the file paths by modifying the function call in the `main.py` file:

```python
if __name__ == "__main__":
    process_wallet_data(
        input_file='path/to/input.txt',
        error_file='path/to/error.txt',
        success_file='path/to/success.txt'
    )
```

## How It Works

1. The tool first reads all entries from the input file.
2. It identifies which entries contain seed phrases and which contain private keys.
3. Seed phrases are checked for duplicates. Duplicate seed phrases are added to the error file.
4. Seed phrases are converted to private keys using the same derivation path as MetaMask.
5. All private keys (both direct entries and those derived from seed phrases) are checked for duplicates.
6. Duplicate private keys are added to the error file.
7. Unique private keys are saved to the success file.

## Statistics

After processing, the tool displays statistics including:
- Total number of profiles processed
- Number of duplicate seed phrases
- Number of duplicate private keys
- Number of unique private keys saved
