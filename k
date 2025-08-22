/*--------------------------------*- C++ -*----------------------------------*\
| =========                 |                                                 |
| \\      /  F ield         | OpenFOAM: The Open Source CFD Toolbox           |
|  \\    /   O peration     | Version:  v2312                                 |
|   \\  /    A nd           | Website:  www.openfoam.com                      |
|    \\/     M anipulation  |                                                 |
\*---------------------------------------------------------------------------*/
FoamFile
{
    version     2.0;
    format      ascii;
    class       volScalarField;
    location    "0";
    object      k;
}
dimensions      [0 2 -2 0 0 0 0];
internalField   uniform 0.015;  // Updated: 1.5 * (0.01 * 10)^2
boundaryField
{
    inlet
    {
        type            fixedValue;
        value           uniform 0.015;  // Updated: 1.5 * (0.01 * 10)^2
    }
    outlet
    {
        type            zeroGradient;
    }
    blade
    {
        type            kqRWallFunction;
        value           uniform 0;
        Cmu             0.09;
        kappa           0.41;
        E               9.8;
        Prt             0.85;
    }
    "blade:.*"
    {
        type            kqRWallFunction;
        value           uniform 0;
        Cmu             0.09;
        kappa           0.41;
        E               9.8;
        Prt             0.85;
    }
    casing
    {
        type            kqRWallFunction;
        value           uniform 0;
        Cmu             0.09;
        kappa           0.41;
        E               9.8;
        Prt             0.85;
    }
}
