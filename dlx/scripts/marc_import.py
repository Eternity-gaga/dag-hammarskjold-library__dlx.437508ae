import sys
from argparse import ArgumentParser
from dlx import DB
from dlx.marc import BibSet, AuthSet

def get_args(**kwargs):
    parser = ArgumentParser(prog='marc-import', description='Import MARC data from file into the database')
    parser.add_argument('--connect', required=True, help='MongoDB connection string')
    parser.add_argument('--database', help='The database to use, if it differs from the one in the connection string')
    parser.add_argument('--type', required=True, choices=['bib', 'auth'], help='Input record type')
    parser.add_argument('--format', required=True, choices=['mrk', 'xml'], help='Input file type')
    parser.add_argument('--skip_auth_check', action='store_true', help='Don\'t enforce auth control on import')
    parser.add_argument('--file', required=True, help='Path to input file')
    parser.add_argument('--skip_prompt', action='store_true', help='Skip confirmation prompt')

    # if run as function convert args to sys.argv
    if kwargs:
        skip_check = kwargs.pop('skip_auth_check')
        skip_prompt = kwargs.pop('skip_prompt')
        sys.argv[1:] = [f'--{key}={val}' for key, val in kwargs.items()]
        if skip_check: sys.argv.append('--skip_auth_check')
        if skip_prompt: sys.argv.append('--skip_prompt')

    return parser.parse_args()

def run(**kwargs):
    """TODO: Implement this function"""
    args = get_args(**kwargs)
    
    # Connect to database
    DB.connect(args.connect, database=args.database)
    
    # Read input file
    with open(args.file, 'rb') as f:
        if args.type == 'bib':
            records = BibSet.from_format(f.read(), args.format)
        else:
            records = AuthSet.from_format(f.read(), args.format)
    
    # Skip auth check if requested
    if not args.skip_auth_check and args.type == 'bib':
        records.check_auth_control()
    
    # Confirm before import unless skipped
    if not args.skip_prompt:
        print(f'About to import {len(records)} {args.type} records')
        response = input('Continue? (y/n): ')
        if response.lower() != 'y':
            print('Aborted')
            return
    
    # Import records
    records.write()
    print(f'Successfully imported {len(records)} {args.type} records')

if __name__ == '__main__':
    run()
