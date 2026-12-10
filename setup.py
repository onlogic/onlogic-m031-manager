'''
Setup file that configures the package.
'''
from setuptools import setup

setup( 
    name='OnLogicM031Manager',
    url='https://github.com/onlogic/onlogic-m031-manager',
    author='OnLogic - Nick Hanna',
    author_email='firmwareengineeringteam@onlogic.com',
    packages=['OnLogicM031Manager'],
    package_dir={'OnLogicM031Manager': 'src'},
    install_requires=['pyserial>=3.4', 'fastcrc>=0.3.2', 'pytest>=7.0.0'],
    version='1.1.0',  # 1.1.0: K42x DIO remote power button (get/set/reset_di_pwr)
    license='BSD-2.0',
    description='Tools for Helix 52x, Karbon 52x and Karbon 42x Peripherals',
    long_description=open('README.rst').read(),
    classifiers=[
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Programming Language :: Python :: 3.12",
        "Programming Language :: Python :: 3.13",
        "Development Status :: 5 - Production/Stable",
        "License :: OSI Approved :: BSD License",
        "Operating System :: Microsoft :: Windows",
        "Operating System :: POSIX :: Linux",
    ]
)