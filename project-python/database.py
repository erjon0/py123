import sqlite3
import json
import os
from datetime import datetime

DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'schools.db')


def get_db_connection():
    """Establish a connection to the SQLite database"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def create_database():
    """Set up the SQLite database with schools and users tables"""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            full_name TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_admin INTEGER DEFAULT 0
        )
    ''')

    # Schools table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS schools (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            country TEXT NOT NULL,
            city TEXT,
            world_rank INTEGER,
            national_rank INTEGER,
            quality_of_education REAL,
            alumni_employment REAL,
            quality_of_faculty REAL,
            publications REAL,
            influence REAL,
            citations REAL,
            patents REAL,
            overall_score REAL,
            year INTEGER DEFAULT 2024,
            website TEXT,
            logo_url TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # User favorites table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_favorites (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            school_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, school_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (school_id) REFERENCES schools(id) ON DELETE CASCADE
        )
    ''')

    # User reviews table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_reviews (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            school_id INTEGER NOT NULL,
            rating INTEGER CHECK(rating >= 1 AND rating <= 5),
            review_text TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (school_id) REFERENCES schools(id) ON DELETE CASCADE
        )
    ''')

    # Insert top 100 world universities data
    top_schools_data = [
        ("Massachusetts Institute of Technology", "USA", "Cambridge", 1, 1, 98.5, 99.2, 97.8, 96.5, 99.1, 98.7, 95.2, 98.1, 2024, "https://www.mit.edu"),
        ("Stanford University", "USA", "Stanford", 2, 2, 97.8, 98.5, 97.2, 95.8, 98.4, 97.9, 94.5, 97.5, 2024, "https://www.stanford.edu"),
        ("Harvard University", "USA", "Cambridge", 3, 3, 99.1, 99.5, 98.5, 97.2, 99.3, 99.1, 93.8, 98.3, 2024, "https://www.harvard.edu"),
        ("University of Oxford", "UK", "Oxford", 4, 1, 98.2, 97.8, 98.1, 96.8, 98.5, 98.2, 92.1, 97.2, 2024, "https://www.ox.ac.uk"),
        ("University of Cambridge", "UK", "Cambridge", 5, 2, 97.9, 97.5, 97.8, 96.5, 98.2, 97.8, 91.5, 96.9, 2024, "https://www.cam.ac.uk"),
        ("California Institute of Technology", "USA", "Pasadena", 6, 4, 96.5, 95.2, 98.2, 94.8, 97.5, 98.5, 96.8, 96.5, 2024, "https://www.caltech.edu"),
        ("ETH Zurich", "Switzerland", "Zurich", 7, 1, 96.8, 94.5, 97.5, 95.2, 96.8, 97.2, 94.2, 95.8, 2024, "https://ethz.ch"),
        ("University of Chicago", "USA", "Chicago", 8, 5, 95.8, 96.2, 96.5, 93.5, 96.2, 96.8, 88.5, 95.2, 2024, "https://www.uchicago.edu"),
        ("University College London", "UK", "London", 9, 3, 95.5, 94.8, 95.8, 94.2, 96.5, 96.2, 89.2, 94.8, 2024, "https://www.ucl.ac.uk"),
        ("Imperial College London", "UK", "London", 10, 4, 95.2, 94.2, 95.5, 93.8, 96.2, 96.5, 91.8, 94.5, 2024, "https://www.imperial.ac.uk"),
        ("National University of Singapore", "Singapore", "Singapore", 11, 1, 94.8, 95.5, 94.2, 92.5, 95.5, 95.2, 90.5, 94.2, 2024, "https://www.nus.edu.sg"),
        ("Princeton University", "USA", "Princeton", 12, 6, 96.2, 97.8, 96.8, 91.2, 95.8, 95.5, 87.5, 94.8, 2024, "https://www.princeton.edu"),
        ("Tsinghua University", "China", "Beijing", 13, 1, 94.5, 93.8, 95.2, 94.5, 95.2, 94.8, 96.2, 94.5, 2024, "https://www.tsinghua.edu.cn"),
        ("Peking University", "China", "Beijing", 14, 2, 94.2, 93.5, 94.8, 93.8, 94.8, 94.5, 92.5, 93.8, 2024, "https://www.pku.edu.cn"),
        ("Yale University", "USA", "New Haven", 15, 7, 95.5, 97.2, 96.2, 90.5, 95.2, 95.8, 86.2, 94.2, 2024, "https://www.yale.edu"),
        ("Columbia University", "USA", "New York", 16, 8, 94.8, 96.5, 95.5, 92.8, 95.5, 95.2, 88.5, 94.5, 2024, "https://www.columbia.edu"),
        ("University of Pennsylvania", "USA", "Philadelphia", 17, 9, 94.5, 96.2, 95.2, 91.5, 94.8, 95.5, 89.2, 94.2, 2024, "https://www.upenn.edu"),
        ("University of Michigan", "USA", "Ann Arbor", 18, 10, 93.8, 94.8, 94.5, 93.2, 94.5, 94.2, 90.8, 93.5, 2024, "https://umich.edu"),
        ("Johns Hopkins University", "USA", "Baltimore", 19, 11, 93.5, 94.2, 95.8, 94.5, 94.8, 95.2, 91.5, 94.2, 2024, "https://www.jhu.edu"),
        ("Cornell University", "USA", "Ithaca", 20, 12, 93.2, 95.5, 94.2, 92.5, 94.2, 94.5, 88.8, 93.5, 2024, "https://www.cornell.edu"),
        ("University of Tokyo", "Japan", "Tokyo", 21, 1, 94.8, 92.5, 95.5, 95.2, 93.8, 93.2, 94.5, 93.8, 2024, "https://www.u-tokyo.ac.jp"),
        ("Duke University", "USA", "Durham", 22, 13, 93.5, 95.8, 94.5, 90.2, 93.5, 94.2, 87.5, 93.2, 2024, "https://www.duke.edu"),
        ("Northwestern University", "USA", "Evanston", 23, 14, 93.2, 95.2, 94.2, 89.8, 93.2, 93.8, 86.8, 92.8, 2024, "https://www.northwestern.edu"),
        ("University of Toronto", "Canada", "Toronto", 24, 1, 93.5, 93.8, 94.8, 92.8, 93.8, 93.5, 89.5, 93.2, 2024, "https://www.utoronto.ca"),
        ("Carnegie Mellon University", "USA", "Pittsburgh", 25, 15, 92.8, 94.5, 95.2, 91.2, 93.5, 94.5, 92.8, 93.5, 2024, "https://www.cmu.edu"),
        ("University of Washington", "USA", "Seattle", 26, 16, 92.5, 93.2, 93.8, 93.5, 93.2, 94.2, 88.5, 92.8, 2024, "https://www.washington.edu"),
        ("University of California, Los Angeles", "USA", "Los Angeles", 27, 17, 93.2, 94.2, 93.5, 92.8, 93.5, 93.2, 87.8, 92.5, 2024, "https://www.ucla.edu"),
        ("New York University", "USA", "New York", 28, 18, 92.2, 94.8, 92.8, 90.5, 93.2, 92.8, 85.5, 91.8, 2024, "https://www.nyu.edu"),
        ("University of California, Berkeley", "USA", "Berkeley", 29, 19, 94.5, 93.5, 95.2, 94.2, 94.5, 94.8, 91.2, 94.2, 2024, "https://www.berkeley.edu"),
        ("University of Edinburgh", "UK", "Edinburgh", 30, 5, 92.5, 92.8, 93.2, 91.5, 92.8, 93.2, 86.5, 91.8, 2024, "https://www.ed.ac.uk"),
        ("Technical University of Munich", "Germany", "Munich", 31, 1, 92.8, 93.5, 94.2, 92.2, 92.5, 93.5, 93.2, 92.8, 2024, "https://www.tum.de"),
        ("EPFL", "Switzerland", "Lausanne", 32, 2, 92.5, 91.8, 94.5, 91.8, 92.8, 93.8, 94.8, 92.5, 2024, "https://www.epfl.ch"),
        ("Kyoto University", "Japan", "Kyoto", 33, 2, 93.2, 91.2, 94.2, 93.8, 92.2, 92.8, 92.5, 92.2, 2024, "https://www.kyoto-u.ac.jp"),
        ("Seoul National University", "South Korea", "Seoul", 34, 1, 92.8, 92.5, 93.8, 92.5, 92.5, 92.5, 93.5, 92.5, 2024, "https://www.snu.ac.kr"),
        ("University of Melbourne", "Australia", "Melbourne", 35, 1, 92.2, 93.2, 92.8, 91.2, 92.2, 92.5, 87.8, 91.5, 2024, "https://www.unimelb.edu.au"),
        ("Hong Kong University", "Hong Kong", "Hong Kong", 36, 1, 92.5, 93.5, 92.5, 89.8, 92.5, 92.2, 86.2, 91.2, 2024, "https://www.hku.hk"),
        ("University of Sydney", "Australia", "Sydney", 37, 2, 91.8, 92.8, 92.2, 90.5, 91.8, 92.2, 86.5, 91.2, 2024, "https://www.sydney.edu.au"),
        ("LMU Munich", "Germany", "Munich", 38, 2, 91.5, 91.2, 93.2, 91.8, 91.5, 92.5, 88.2, 91.2, 2024, "https://www.lmu.de"),
        ("King's College London", "UK", "London", 39, 6, 91.2, 92.5, 91.8, 90.2, 91.8, 92.2, 85.8, 90.8, 2024, "https://www.kcl.ac.uk"),
        ("McGill University", "Canada", "Montreal", 40, 2, 91.5, 92.2, 92.5, 90.8, 91.5, 91.8, 86.8, 90.8, 2024, "https://www.mcgill.ca"),
        ("University of Manchester", "UK", "Manchester", 41, 7, 91.2, 91.5, 91.5, 91.2, 91.2, 91.5, 87.5, 90.5, 2024, "https://www.manchester.ac.uk"),
        ("Australian National University", "Australia", "Canberra", 42, 3, 91.5, 90.8, 92.8, 90.5, 91.2, 91.5, 86.2, 90.5, 2024, "https://www.anu.edu.au"),
        ("University of British Columbia", "Canada", "Vancouver", 43, 3, 91.2, 91.5, 92.2, 90.8, 91.5, 91.2, 87.2, 90.5, 2024, "https://www.ubc.ca"),
        ("KAIST", "South Korea", "Daejeon", 44, 2, 91.8, 90.5, 93.5, 92.2, 91.2, 92.2, 94.2, 91.8, 2024, "https://www.kaist.ac.kr"),
        ("Nanyang Technological University", "Singapore", "Singapore", 45, 2, 91.5, 91.8, 92.5, 91.5, 91.5, 91.8, 92.8, 91.5, 2024, "https://www.ntu.edu.sg"),
        ("Fudan University", "China", "Shanghai", 46, 3, 91.2, 90.8, 91.8, 91.5, 90.8, 91.2, 89.5, 90.5, 2024, "https://www.fudan.edu.cn"),
        ("Shanghai Jiao Tong University", "China", "Shanghai", 47, 4, 91.5, 90.5, 92.2, 92.2, 90.5, 91.5, 91.8, 90.8, 2024, "https://www.sjtu.edu.cn"),
        ("Zhejiang University", "China", "Hangzhou", 48, 5, 90.8, 89.8, 91.5, 92.5, 90.2, 91.2, 92.5, 90.5, 2024, "https://www.zju.edu.cn"),
        ("University of Wisconsin-Madison", "USA", "Madison", 49, 20, 90.5, 91.8, 91.2, 91.5, 90.8, 91.2, 88.5, 90.5, 2024, "https://www.wisc.edu"),
        ("University of Texas at Austin", "USA", "Austin", 50, 21, 90.2, 92.5, 90.8, 90.8, 90.5, 90.8, 87.8, 90.2, 2024, "https://www.utexas.edu"),
        ("University of Illinois at Urbana-Champaign", "USA", "Champaign", 51, 22, 90.5, 91.2, 91.5, 91.2, 90.2, 91.5, 90.2, 90.5, 2024, "https://illinois.edu"),
        ("Brown University", "USA", "Providence", 52, 23, 91.8, 93.5, 91.2, 87.5, 90.5, 90.2, 82.5, 89.5, 2024, "https://www.brown.edu"),
        ("University of Southern California", "USA", "Los Angeles", 53, 24, 90.2, 92.8, 90.5, 89.2, 90.5, 90.2, 86.5, 89.8, 2024, "https://www.usc.edu"),
        ("Delft University of Technology", "Netherlands", "Delft", 54, 1, 90.5, 90.2, 91.8, 90.5, 90.2, 91.2, 92.5, 90.5, 2024, "https://www.tudelft.nl"),
        ("University of Amsterdam", "Netherlands", "Amsterdam", 55, 2, 90.2, 89.8, 90.5, 89.8, 90.5, 90.8, 85.2, 89.5, 2024, "https://www.uva.nl"),
        ("Sorbonne University", "France", "Paris", 56, 1, 90.5, 88.5, 91.2, 91.2, 90.2, 90.8, 86.8, 89.8, 2024, "https://www.sorbonne-universite.fr"),
        ("University of Queensland", "Australia", "Brisbane", 57, 4, 89.8, 90.5, 90.2, 89.5, 89.8, 90.2, 85.8, 89.2, 2024, "https://www.uq.edu.au"),
        ("Monash University", "Australia", "Melbourne", 58, 5, 89.5, 90.2, 90.5, 89.8, 89.5, 89.8, 86.2, 89.2, 2024, "https://www.monash.edu"),
        ("University of Hong Kong Science and Technology", "Hong Kong", "Hong Kong", 59, 2, 90.2, 90.8, 91.2, 88.5, 90.2, 90.5, 90.8, 90.2, 2024, "https://www.ust.hk"),
        ("Osaka University", "Japan", "Osaka", 60, 3, 89.8, 89.2, 90.8, 90.8, 89.2, 89.8, 89.5, 89.5, 2024, "https://www.osaka-u.ac.jp"),
        ("University of Copenhagen", "Denmark", "Copenhagen", 61, 1, 89.5, 88.8, 90.5, 90.2, 89.5, 90.5, 86.2, 89.2, 2024, "https://www.ku.dk"),
        ("KU Leuven", "Belgium", "Leuven", 62, 1, 89.8, 88.5, 90.8, 90.5, 89.2, 90.2, 88.5, 89.5, 2024, "https://www.kuleuven.be"),
        ("University of Zurich", "Switzerland", "Zurich", 63, 3, 89.2, 88.2, 90.2, 89.8, 89.5, 90.2, 85.8, 88.8, 2024, "https://www.uzh.ch"),
        ("University of New South Wales", "Australia", "Sydney", 64, 6, 89.5, 90.8, 89.8, 88.5, 89.2, 89.5, 87.2, 89.2, 2024, "https://www.unsw.edu.au"),
        ("Chinese University of Hong Kong", "Hong Kong", "Hong Kong", 65, 3, 89.2, 89.8, 90.2, 88.2, 89.5, 89.8, 86.5, 88.8, 2024, "https://www.cuhk.edu.hk"),
        ("University of Bristol", "UK", "Bristol", 66, 8, 89.5, 89.2, 89.8, 88.5, 89.2, 89.5, 84.8, 88.5, 2024, "https://www.bristol.ac.uk"),
        ("Heidelberg University", "Germany", "Heidelberg", 67, 3, 89.2, 88.5, 90.5, 89.8, 88.8, 89.8, 85.2, 88.5, 2024, "https://www.uni-heidelberg.de"),
        ("Tohoku University", "Japan", "Sendai", 68, 4, 89.5, 88.2, 90.2, 90.5, 88.5, 89.2, 89.8, 88.8, 2024, "https://www.tohoku.ac.jp"),
        ("Yonsei University", "South Korea", "Seoul", 69, 3, 89.2, 90.2, 89.5, 88.2, 88.8, 89.2, 87.5, 88.5, 2024, "https://www.yonsei.ac.kr"),
        ("Korea University", "South Korea", "Seoul", 70, 4, 89.5, 90.5, 89.2, 87.8, 88.5, 88.8, 86.8, 88.2, 2024, "https://www.korea.ac.kr"),
        ("University of Warwick", "UK", "Coventry", 71, 9, 89.2, 90.2, 89.5, 87.2, 88.8, 89.2, 84.2, 88.2, 2024, "https://www.warwick.ac.uk"),
        ("University of Glasgow", "UK", "Glasgow", 72, 10, 88.8, 89.5, 89.2, 87.8, 88.5, 89.2, 84.5, 87.8, 2024, "https://www.gla.ac.uk"),
        ("Purdue University", "USA", "West Lafayette", 73, 25, 88.5, 90.2, 89.8, 89.2, 88.2, 89.5, 90.5, 88.8, 2024, "https://www.purdue.edu"),
        ("University of Minnesota", "USA", "Minneapolis", 74, 26, 88.2, 89.5, 89.2, 89.5, 88.5, 89.2, 87.2, 88.2, 2024, "https://www.umn.edu"),
        ("Boston University", "USA", "Boston", 75, 27, 88.8, 90.5, 88.5, 86.8, 88.2, 88.5, 83.8, 87.5, 2024, "https://www.bu.edu"),
        ("University of Science and Technology of China", "China", "Hefei", 76, 6, 88.5, 87.2, 90.2, 90.5, 88.2, 89.8, 92.8, 89.2, 2024, "https://www.ustc.edu.cn"),
        ("Nanjing University", "China", "Nanjing", 77, 7, 88.2, 87.5, 89.5, 89.8, 87.8, 88.8, 88.2, 88.2, 2024, "https://www.nju.edu.cn"),
        ("National Taiwan University", "Taiwan", "Taipei", 78, 1, 88.5, 88.8, 89.2, 88.5, 88.2, 88.5, 87.5, 88.2, 2024, "https://www.ntu.edu.tw"),
        ("University of Leeds", "UK", "Leeds", 79, 11, 88.2, 89.2, 88.5, 87.2, 87.8, 88.5, 84.2, 87.5, 2024, "https://www.leeds.ac.uk"),
        ("University of Sheffield", "UK", "Sheffield", 80, 12, 88.5, 89.5, 88.2, 86.8, 87.5, 88.2, 85.5, 87.5, 2024, "https://www.sheffield.ac.uk"),
        ("University of Birmingham", "UK", "Birmingham", 81, 13, 88.2, 89.2, 88.5, 87.5, 87.8, 88.2, 85.2, 87.5, 2024, "https://www.birmingham.ac.uk"),
        ("Durham University", "UK", "Durham", 82, 14, 89.2, 90.5, 88.2, 85.5, 87.5, 87.8, 82.5, 87.2, 2024, "https://www.durham.ac.uk"),
        ("University of Southampton", "UK", "Southampton", 83, 15, 87.8, 88.5, 88.2, 87.8, 87.5, 88.5, 86.2, 87.5, 2024, "https://www.southampton.ac.uk"),
        ("University of Nottingham", "UK", "Nottingham", 84, 16, 87.5, 88.8, 87.8, 86.8, 87.2, 87.8, 84.5, 87.2, 2024, "https://www.nottingham.ac.uk"),
        ("Penn State University", "USA", "State College", 85, 28, 87.2, 89.2, 88.2, 88.5, 87.5, 88.2, 87.8, 87.5, 2024, "https://www.psu.edu"),
        ("University of Maryland", "USA", "College Park", 86, 29, 87.5, 88.5, 88.5, 88.2, 87.2, 88.5, 88.5, 87.8, 2024, "https://www.umd.edu"),
        ("Ohio State University", "USA", "Columbus", 87, 30, 87.2, 89.5, 87.8, 87.8, 87.5, 87.8, 86.2, 87.2, 2024, "https://www.osu.edu"),
        ("Rice University", "USA", "Houston", 88, 31, 88.8, 91.2, 89.2, 85.2, 87.2, 87.5, 84.2, 87.5, 2024, "https://www.rice.edu"),
        ("Vanderbilt University", "USA", "Nashville", 89, 32, 89.2, 91.5, 88.5, 84.8, 87.5, 87.2, 83.5, 87.2, 2024, "https://www.vanderbilt.edu"),
        ("Emory University", "USA", "Atlanta", 90, 33, 88.5, 90.2, 88.2, 85.8, 87.2, 88.2, 84.8, 87.2, 2024, "https://www.emory.edu"),
        ("University of Adelaide", "Australia", "Adelaide", 91, 7, 87.5, 88.2, 87.8, 86.5, 87.2, 87.5, 84.5, 86.8, 2024, "https://www.adelaide.edu.au"),
        ("University of Auckland", "New Zealand", "Auckland", 92, 1, 87.8, 88.5, 87.5, 85.8, 87.5, 87.2, 83.8, 86.8, 2024, "https://www.auckland.ac.nz"),
        ("Trinity College Dublin", "Ireland", "Dublin", 93, 1, 88.2, 88.8, 87.8, 85.2, 87.2, 87.5, 82.8, 86.5, 2024, "https://www.tcd.ie"),
        ("University of Helsinki", "Finland", "Helsinki", 94, 1, 87.5, 86.8, 88.5, 87.8, 87.2, 88.2, 84.2, 86.8, 2024, "https://www.helsinki.fi"),
        ("Uppsala University", "Sweden", "Uppsala", 95, 1, 87.8, 87.2, 88.2, 87.5, 87.5, 87.8, 84.8, 86.8, 2024, "https://www.uu.se"),
        ("Lund University", "Sweden", "Lund", 96, 2, 87.5, 87.5, 88.5, 87.2, 87.2, 87.5, 85.2, 86.8, 2024, "https://www.lu.se"),
        ("University of Oslo", "Norway", "Oslo", 97, 1, 87.2, 86.5, 88.2, 87.8, 87.2, 87.8, 84.5, 86.5, 2024, "https://www.uio.no"),
        ("University of Vienna", "Austria", "Vienna", 98, 1, 87.5, 86.8, 87.8, 87.2, 86.8, 87.5, 83.8, 86.2, 2024, "https://www.univie.ac.at"),
        ("University of Groningen", "Netherlands", "Groningen", 99, 3, 87.2, 87.5, 87.5, 86.8, 86.8, 87.2, 84.2, 86.2, 2024, "https://www.rug.nl"),
        ("University of Alberta", "Canada", "Edmonton", 100, 4, 87.5, 87.8, 87.2, 87.2, 86.5, 87.2, 85.8, 86.5, 2024, "https://www.ualberta.ca"),
    ]

    for school in top_schools_data:
        cursor.execute('''
            INSERT OR IGNORE INTO schools 
            (name, country, city, world_rank, national_rank, quality_of_education, 
             alumni_employment, quality_of_faculty, publications, influence, 
             citations, patents, overall_score, year, website)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', school)

    conn.commit()
    conn.close()
    print("Database created and seeded successfully!")


if __name__ == "__main__":
    create_database()
