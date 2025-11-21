from setuptools import setup, find_packages

setup(
    name='datadog-log-parser',
    version='0.1.0',
    author='Your Name',
    author_email='your.email@example.com',
    description='A parser for Datadog logs to extract relevant information.',
    packages=find_packages(where='src'),
    package_dir={'': 'src'},
    install_requires=[
        # List dependencies here, e.g.:
        # 'some-library>=1.0.0',
    ],
    tests_require=[
        'pytest',
    ],
    classifiers=[
        'Programming Language :: Python :: 3',
        'License :: OSI Approved :: MIT License',
        'Operating System :: OS Independent',
    ],
    python_requires='>=3.6',
)